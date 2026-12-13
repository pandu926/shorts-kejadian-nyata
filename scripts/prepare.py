"""Bangun timeline 30 fps, klip lokal dan campuran dari recipe.json."""

import argparse
import json
import shutil
import subprocess as sp
import tempfile
import wave
from pathlib import Path

import numpy as np
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import ASSETS, render

SR = 48000
SPF = SR // 30


def decode(path, at=0, duration=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(at), "-i", str(path)]
    if duration is not None:
        cmd += ["-t", str(duration)]
    raw = sp.check_output(
        cmd + ["-map", "0:a:0", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"]
    )
    a = np.frombuffer(raw, dtype="<f4").reshape(-1, 2)
    if not len(a) or not np.isfinite(a).all() or abs(a).max() < 0.0001:
        raise ValueError(f"Audio kosong: {path}")
    return a / abs(a).max()


def prepare(recipe, dest):
    root = recipe.resolve().parent
    pr = json.loads(recipe.read_text(encoding="utf8"))
    if dest.exists():
        raise FileExistsError("Pilih direktori baru: " + str(dest))
    dest.parent.mkdir(parents=True, exist_ok=True)

    def local(key):
        path = (root / key).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("Periksa aset " + key)
        return path

    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        out = Path(tmp) / "build"
        out.mkdir()

        def copy(name, key):
            src = local(key)
            target = name + src.suffix.lower()
            shutil.copyfile(src, out / target)
            return target

        pr["background"] = copy("bg", pr["background"])
        pr["audio"] = "master.wav"
        for k, c in pr.get("comments", {}).items():
            if not c.get("url", "").startswith(("https://", "http://")):
                raise ValueError("Sumber komentar " + k + " belum dicatat")
            c.pop("url")
            c.pop("author", None)
        music = pr.pop("music", "playful")
        bed = (
            decode(ASSETS / "playful.flac" if music == "playful" else local(music))
            if music
            else None
        )
        position = 0
        mix = []
        joins = []
        for i, s in enumerate(pr["shots"]):
            typ = s["type"]
            live = typ == "location"
            at = s.pop("in", 0)
            if live:
                if "voice" in s:
                    raise ValueError("Gunakan audio asli tanpa voice pada location")
                audio = decode(local(s["file"]), at, s.pop("duration"))
            else:
                audio = decode(local(s.pop("voice")))
            n = int(
                np.ceil(
                    (len(audio) + round(SR * s.pop("pause", 0 if live else 0.09))) / SPF
                )
            )
            if n * SPF < len(audio):
                raise ValueError("Jeda negatif")
            s.update(frames=n, speech=len(audio) / SR, offset=0)
            if typ in ("location", "clip"):
                source = local(s["file"])
                s["file"] = f"v{i}.mp4"
                w, h = (720, 904) if live else (720, 1280)
                filt = ["fps=30"]
                if "region" in s:
                    x, y, cw, ch = map(int, s.pop("region"))
                    if min(x, y) < 0 or min(cw, ch) <= 0:
                        raise ValueError("Crop di luar gambar")
                    filt.append(f"crop={cw}:{ch}:{x}:{y}")
                filt += [
                    f"scale={w}:{h}:force_original_aspect_ratio=increase",
                    f"crop={w}:{h}",
                    "setsar=1",
                ]
                sp.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-ss",
                        str(at),
                        "-i",
                        str(source),
                        "-an",
                        "-vf",
                        ",".join(filt),
                        "-frames:v",
                        str(n),
                        "-c:v",
                        "libx264",
                        "-preset",
                        "veryfast",
                        "-crf",
                        "15",
                        "-pix_fmt",
                        "yuv420p",
                        str(out / s["file"]),
                    ],
                    check=True,
                )
            else:
                for key in ["person", "card", "file"]:
                    if key in s:
                        s[key] = copy(f"s{i}-{key}", s[key])
            part = np.zeros((n * SPF, 2), dtype=np.float32)
            part[: len(audio)] = audio * (0.87 if live else 0.8)
            edge = min(240, len(audio) // 2)
            if edge:
                part[:edge] *= np.linspace(0, 1, edge)[:, None]
                part[len(audio) - edge : len(audio)] *= np.linspace(1, 0, edge)[:, None]
            if bed is not None:
                loop = (np.arange(len(part)) + position) % len(bed)
                gain = np.minimum(1, np.minimum(loop, len(bed) - 1 - loop) / 2400)
                part += bed[loop] * gain[:, None] * (0.04 if live else 0.14)
            for ts, key, gain in s.pop("sfx", []):
                if (
                    key
                    not in [
                        f.stem for f in ASSETS.glob("*.flac") if f.stem != "playful"
                    ]
                    or not 0 <= ts < len(part) / SR
                    or not 0 <= gain <= 1
                ):
                    raise ValueError("Cue efek tidak valid")
                a = decode(ASSETS / (key + ".flac"))
                j = round(ts * SR)
                sl = part[j : j + len(a)]
                sl += a[: len(sl)] * gain
            if i:
                joins.append(round(position / SR, 6))
            mix.append(part)
            position += len(part)
        y = np.concatenate(mix)
        k = min(len(y), 12000)
        y[-k:] *= np.linspace(1, 0, k)[:, None]
        with wave.open(str(out / "master.wav"), "wb") as f:
            f.setparams((2, 2, SR, 0, "NONE", "not compressed"))
            f.writeframes((y / np.max(abs(y)) * 30000).astype("<i2").tobytes())
        target = out / "project.json"
        target.write_text(json.dumps(pr, ensure_ascii=False, indent=2), encoding="utf8")
        render(target, out / "preview.jpg", True)
        (out / "joins.txt").write_text(" ".join(map(str, joins)))
        out.rename(dest)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("recipe", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    prepare(args.recipe, args.output)
