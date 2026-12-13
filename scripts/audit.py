"""Generate time-indexed review sheets and a per-frame change log for one video."""
from pathlib import Path
import argparse, csv, json, math, subprocess
from collections import deque
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('video',type=Path)
p.add_argument('out',type=Path)
p.add_argument('--fps',type=float,default=1,help='Overview samples per second')
p.add_argument('--threshold',type=float,default=14,help='Mean absolute RGB difference')
p.add_argument('--window',type=float,nargs=2,metavar=('START','END'),help='Review all frames in [START,END) seconds')
p.add_argument('--joins',type=float,nargs='+',default=[],help='Additional edit points in seconds')
a=p.parse_args()
if a.fps<=0 or a.threshold<=0 or (a.window and not 0<=a.window[0]<a.window[1]):p.error('Invalid interval or threshold')
a.out.mkdir(parents=True,exist_ok=True)
if any(a.out.iterdir()):p.error('Use a new empty output directory')
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','json',str(a.video)]))
times=[float(r['best_effort_timestamp_time']) for r in data['frames']]
if not times:raise SystemExit('No frames')
times=[v-times[0] for v in times]
if any(y<x for x,y in zip(times,times[1:])):raise SystemExit('Nonmonotonic timestamps')
cap=cv2.VideoCapture(str(a.video));cv2.setNumThreads(2)
fontpath=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
font=ImageFont.truetype(str(fontpath),15) if fontpath.exists() else ImageFont.load_default()
class Sheet:
 def __init__(self,name):self.name=name;self.n=0;self.last=-1;self.page=None
 def add(self,r):
  i,t,im=r
  if i<=self.last:return
  self.last=i;j=self.n%10
  if j==0:self.page=Image.new('RGB',(1250,950),'#131924')
  x=j%5*250;y=j//5*475
  self.page.paste(im,(x+(250-im.width)//2,y+(430-im.height)//2))
  ImageDraw.Draw(self.page).text((x+10,y+439),f'F{i:05}   {t:08.3f} s',font=font,fill='white')
  self.n+=1
  if j==9:self.save()
 def save(self):
  if self.page is None:return
  self.page.save(a.out/f'{self.name}-{(self.n+9)//10:03}.jpg',quality=91);self.page=None
overview,cuts,detail=[Sheet(n) for n in ('overview','cuts','detail')]
recent=deque(maxlen=3);follow=-1;sample=0;hits=0
with (a.out/'frames.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['frame_zero_based','time_s','mean_abs_rgb','candidate','requested_join'])
 for i,t in enumerate(times):
  ok,img=cap.read()
  if not ok:raise SystemExit(f'Decode stopped at {i}')
  h,b=img.shape[:2];s=min(242/b,430/h)
  small=cv2.resize(img,(max(1,round(b*s)),max(1,round(h*s))),interpolation=cv2.INTER_AREA)
  rec=(i,t,Image.fromarray(cv2.cvtColor(small,cv2.COLOR_BGR2RGB)))
  m=cv2.resize(small,(54,96),interpolation=cv2.INTER_AREA)
  delta=float(np.mean(cv2.absdiff(m,prev))) if i else 0;prev=m
  hit=delta>=a.threshold;hits+=int(hit)
  join=any((times[i-1] if i else -1)<v<=t for v in a.joins)
  w.writerow([i,f'{t:.6f}',round(delta,3),int(hit),int(join)])
  if t+1e-6>=sample/a.fps:
   overview.add(rec);sample=math.floor((t+1e-6)*a.fps)+1
  if a.window and a.window[0]<=t<a.window[1]:detail.add(rec)
  if hit or join:
   for old in recent:cuts.add(old)
   follow=i+3
  if i<=follow or i==0 or i==len(times)-1:cuts.add(rec)
  recent.append(rec)
 if cap.read()[0]:raise SystemExit('Timestamp count mismatch')
cap.release()
for sheet in (overview,cuts,detail):sheet.save()
print(json.dumps(dict(frames=len(times),overview=overview.n,candidates=hits,cut_frames=cuts.n,detail=detail.n)))
