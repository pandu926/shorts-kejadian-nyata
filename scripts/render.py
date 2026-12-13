"""Renderer vertikal dengan adegan dari JSON dan audio master lokal."""

import argparse
import functools
import json
import os
import subprocess as sp
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ASSETS = Path(__file__).resolve().parents[1] / "assets"
cv2.setNumThreads(2)
W, H = 720, 1280
white = "#ffffff"
yellow = "#ffdc23"
red = "#ff3049"
black = "#10101b"


@functools.lru_cache(None)
def font(sz):
    return ImageFont.truetype(str(ASSETS / "Lato-Black.ttf"), sz)


def txt(im, x, y, s, z, c=white, sw=0, anchor="mm", mx=664):
    while z > 16 and font(z).getlength(s) > mx:
        z -= 1
    if font(z).getlength(s) > mx:
        raise ValueError("Teks terlalu panjang " + s)
    ImageDraw.Draw(im).text(
        (x, y),
        s,
        font=font(z),
        fill=c,
        stroke_width=sw,
        stroke_fill="#0d0b18",
        anchor=anchor,
    )


def box(im, x, y, s, z, bg=black, col=white):
    while z > 20 and font(z).getlength(s) > 646:
        z -= 1
    if font(z).getlength(s) > 646:
        raise ValueError("Pecah teks " + s)
    w = font(z).getlength(s) / 2 + 16
    ImageDraw.Draw(im).rounded_rectangle(
        (x - w, y - z * 0.78, x + w, y + z * 0.78), radius=8, fill=bg
    )
    txt(im, x, y - 1, s, z, col)


def fit(im, w, h):
    return ImageOps.fit(im, (w, h), method=Image.Resampling.BILINEAR)


def paste(im, p, x, y):
    im.paste(
        p,
        (int(x - p.width / 2), int(y - p.height / 2)),
        p if p.mode == "RGBA" else None,
    )


def zoom(im, z, x=360, y=640):
    w, h = im.size
    a = cv2.getRotationMatrix2D((x, y), 0, z)
    return Image.fromarray(
        cv2.warpAffine(np.asarray(im), a, (w, h), borderMode=cv2.BORDER_REPLICATE)
    )


def dark(im, b=0.45):
    return ImageEnhance.Brightness(im).enhance(b)


def blur(im):
    return dark(
        fit(im, (90), (160)).filter(ImageFilter.GaussianBlur(2)).resize((W, H)), 0.42
    )


def comment(c, active):
    lines = []
    line = ""
    for w in c["text"].split():
        if font(29).getlength(w) > 489:
            raise ValueError("Kata melebihi kartu komentar")
        if font(29).getlength(line + " " + w) > 489:
            lines.append(line)
            line = ""
        line = (line + " " + w).strip()
    lines.append(line)
    if len(lines) > 4:
        raise ValueError("Pilih kutipan lebih pendek dan tandai elipsis")
    im = Image.new(
        "RGB", (645, 122 + 38 * len(lines)), "#101116" if active else "#191a21"
    )
    dr = ImageDraw.Draw(im)
    if active:
        dr.rounded_rectangle((2, 2, 642, im.height - 3), 17, outline=yellow, width=4)
    dr.ellipse((22, 25, 78, 81), fill=c.get("color", "#5b43ae"))
    txt(im, 50, 53, "•", 32)
    txt(
        im,
        97,
        38,
        c.get("author", "Pengguna YouTube"),
        21,
        "#b3b3bd",
        anchor="lm",
        mx=485,
    )
    for j, l in enumerate(lines):
        txt(im, 97, 82 + j * 38, l, 29, white, anchor="lm")
    if "likes" in c:
        txt(
            im,
            97,
            im.height - 33,
            "Balas     ·     " + str(c["likes"]) + " suka",
            19,
            "#b9bac6",
            anchor="lm",
        )
    return im


def sub(im, s, real):
    z = 33
    while z > 24 and font(z).getlength(s) > 592:
        z -= 1
    if font(z).getlength(s) > 592:
        raise ValueError("Pecah subtitle: " + s)
    box(
        im,
        347,
        998 if real else 910,
        s,
        z,
        "#fff6df" if real else "#12121a",
        black if real else white,
    )


def shot_frames(root, pr, sh, back, cm, preview):
    kind = sh["type"]
    n = sh["frames"]
    offset = sh.get("offset", 0)
    speech = sh.get("speech", n / 30)
    caps = sh.get("captions", [])
    if n <= 0 or speech <= 0 or not sh["source"].strip():
        raise ValueError("Durasi/sumber kosong")
    if any(
        t < 0 or t + offset >= n / 30 or (i and t <= caps[i - 1][0])
        for i, (t, _) in enumerate(caps)
    ):
        raise ValueError("Periksa timestamp subtitle")

    def load(key, mode="RGB"):
        return Image.open(root / sh[key]).convert(mode)

    video = None
    if kind == "hook":
        fg = load("person", "RGBA")
        if fg.getchannel("A").getextrema() != (0, 255):
            raise ValueError("Pakai PNG subjek terpisah dengan latar transparan")
        rim = Image.new("RGBA", fg.size, "white")
        rim.putalpha(fg.getchannel("A").filter(ImageFilter.MaxFilter(9)))
        rim.alpha_composite(fg)
        header = dark(
            fit(Image.open(root / pr["background"]).convert("RGB"), 720, 1280), 0.48
        )
        card = ImageOps.expand(fit(load("card"), 295, 475), 8, "white").rotate(
            9, expand=True, resample=Image.Resampling.BICUBIC
        )
        if len(sh["title"]) != 3:
            raise ValueError("Judul harus 3 baris")
    elif kind in ["clip", "location"]:
        video = cv2.VideoCapture(str(root / sh["file"]))
        if abs(video.get(5) - 30) > 0.001 or video.get(7) < n:
            raise ValueError("Gunakan klip CFR 30 fps dengan frame cukup")
    elif kind in ["photo", "article", "statement", "compare"]:
        still = load("file")
    elif kind not in ["scroll", "focus"]:
        raise ValueError(kind)
    try:
        for k in [n // 2] if preview else range(n):
            t = k / 30
            q = t - offset
            p = min(1, max(0, q / speech))
            if kind == "hook":
                im = zoom(header, 1 + 0.07 * p)
                paste(im, card, 226, 463)
                scale = (0.85 + 0.15 * min(1, t / 0.22) + 0.04 * p) * min(
                    600 / rim.width, 820 / rim.height
                )
                paste(
                    im,
                    rim.resize((int(rim.width * scale), int(rim.height * scale))),
                    450,
                    724,
                )
                for j, (s, z, c) in enumerate(
                    zip(sh["title"], [68, 78, 83], [white, yellow, red])
                ):
                    if t > 0.04 + j * 0.065:
                        txt(im, 348, 765 + j * 83, s, z, c, 8)
            elif video is not None:
                if preview:
                    video.set(1, k)
                ok, a = video.read()
                if not ok:
                    raise ValueError("Gagal decode " + sh["file"])
                if kind == "location":
                    pic = Image.fromarray(cv2.resize(a, (720, 904))[:, :, ::-1])
                    im = blur(pic)
                    im.paste(pic, (0, 170))
                    box(im, 342, 216, "SUARA ASLI", 23, red)
                else:
                    im = zoom(
                        Image.fromarray(cv2.resize(a, (720, 1280))[:, :, ::-1]),
                        1.015 + 0.075 * p,
                    )
                    if "tag" in sh and p >= sh.get("tag_at", 0):
                        if sh.get("emphasis"):
                            txt(im, 350, 720, sh["tag"], 55, yellow, 6)
                        else:
                            box(
                                im,
                                350,
                                760 if sh.get("tag_at", 0) == 0 else 722,
                                sh["tag"],
                                32,
                                red,
                            )
            elif kind == "photo":
                im = zoom(fit(still, W, H), 1.03 + 0.16 * p, 220, 340)
                if sh.get("labels"):
                    box(im, 340, 665, sh["labels"][0], 44, yellow, black)
                    box(im, 340, 734, sh["labels"][1], 27)
            elif kind in ["scroll", "focus"]:
                im = dark(back, 0.49)
                if kind == "scroll":
                    y = 205 - int(p * sh.get("distance", 750))
                    for key in sh["ids"]:
                        a = cm[key][0]
                        im.paste(a, (33, y))
                        y += a.height + 14
                else:
                    if len(sh["ids"]) != 3:
                        raise ValueError("Gunakan tiga ID, pilihan aktif di tengah")
                    for b, key in zip([-1, 0, 1], sh["ids"]):
                        a = cm[key][int(b == 0)]
                        if b:
                            a = dark(a, 0.47)
                        else:
                            sc = 0.94 + 0.06 * min(1, max(0, q) / 0.15) + 0.018 * p
                            a = a.resize((int(sc * a.width), int(sc * a.height)))
                        paste(im, a, 352, 600 + b * 259 + max(0, int(60 - 400 * q)))
                ImageDraw.Draw(im).rectangle((0, 0, 720, 198), fill="#0e1016")
                txt(im, 350, 157, "Komentar", 40)
                box(im, 350, 1050, "TEKS ASLI  •  AKUN DISAMARKAN", 20)
            elif kind == "statement":
                im = back.copy()
                paste(im, still.resize((650, 731)), 350, 610)
                if p > 0.25:
                    ImageDraw.Draw(im).rounded_rectangle(
                        tuple(sh["rect"]), 10, outline=red, width=5
                    )
            elif kind == "article":
                im = back.copy()
                marks = sh.get("marks", [])
                z = (
                    ((0.805 + 0.012 * p) if marks else (0.745 + 0.042 * p))
                    * 860
                    / still.width
                )
                art = still.resize((int(still.width * z), int(still.height * z)))
                x = int(353 - art.width / 2)
                y = 104 if marks else int(138 - 30 * p)
                im.paste(art, (x, y))
                dr = ImageDraw.Draw(im, "RGBA")
                for j, (ax, ay, w, h) in enumerate(marks):
                    u = min(1, max(0, (q - j * 0.55) * 2))
                    if u:
                        dr.rectangle(
                            (
                                x + ax * z,
                                y + ay * z,
                                x + (ax + w * u) * z,
                                y + (ay + h) * z,
                            ),
                            fill=(255, 207, 0, 105),
                        )
            elif kind == "compare":
                im = back.copy()
                paste(im, cm[sh["comment"]][1], 352, 396)
                txt(im, 350, 568, "↓", 76, yellow, 4)
                paste(im, still.crop(sh["crop"]).resize((646, 216)), 351, 729)
                if p > 0.47:
                    box(im, 349, 828, sh["tag"], 32, "#00755b")
            caption = next((s for at, s in reversed(caps) if q >= at), "")
            if caption:
                sub(im, caption, kind == "location")
            if kind not in ["scroll", "focus"]:
                txt(im, 356, 88, pr.get("brand", ""), 34, white, 3)
            box(im, 350, 1134, sh["source"], 20)
            if sh.get("flash") and 0 <= q < 0.21:
                im = Image.blend(
                    im,
                    Image.new("RGB", im.size, (255, 238, 193)),
                    0.83 * (1 - q / 0.21),
                )
            yield im
    finally:
        if video is not None:
            video.release()


def render(project, out, preview):
    root = project.resolve().parent
    pr = json.loads(project.read_text(encoding="utf8"))
    shots = pr["shots"]
    back = blur(Image.open(root / pr["background"]).convert("RGB"))
    cm = {
        k: [comment(v, b) for b in [False, True]]
        for k, v in pr.get("comments", {}).items()
    }
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    frames = sum(s["frames"] for s in shots)
    if preview:
        sheet = Image.new("RGB", (1080, 384 * ((len(shots) + 4) // 5)))
        for idx, sh in enumerate(shots):
            sheet.paste(
                next(shot_frames(root, pr, sh, back, cm, True)).resize((216, 384)),
                (idx % 5 * 216, idx // 5 * 384),
            )
        sheet.save(out, quality=95)
        return
    audio = root / pr["audio"]
    duration = float(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(audio),
            ]
        )
    )
    if abs(duration - frames / 30) > 0.035:
        raise ValueError(
            f"Audio {duration}s vs {frames / 30}s gambar. Perbaiki timeline."
        )
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        dst = Path(tmp) / "video.mp4"
        cmd = (
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "720x1280",
                "-r",
                "30",
                "-i",
                "-",
                "-i",
            ]
            + [str(audio)]
            + [
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=6",
                "-ar",
                "48000",
                "-c:v",
                "libx264",
                "-threads",
                "5",
                "-preset",
                "veryfast",
                "-crf",
                "17",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                "-shortest",
            ]
            + [str(dst)]
        )
        with sp.Popen(cmd, stdin=sp.PIPE) as proc:
            for idx, sh in enumerate(shots):
                print(idx + 1, sh["type"], flush=True)
                for im in shot_frames(root, pr, sh, back, cm, False):
                    proc.stdin.write(im.tobytes())
        if proc.returncode:
            raise RuntimeError("FFmpeg gagal")
        os.replace(dst, out)
    print(frames, "frames")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--preview", action="store_true")
    args = cli.parse_args()
    render(args.project, args.output, args.preview)
