"""Ekstrak subjek dengan poligon manual dari foto asli."""

from pathlib import Path
import argparse, json
from PIL import Image, ImageDraw, ImageOps


def cutout(image, polygon, out):
    im = ImageOps.exif_transpose(Image.open(image)).convert("RGBA")
    pts = json.loads(Path(polygon).read_text(encoding="utf8"))
    if len(pts) < 3 or not all(
        0 <= x <= im.width and 0 <= y <= im.height for x, y in pts
    ):
        raise ValueError(f"Koordinat harus sesuai gambar {im.size}")
    mask = Image.new("L", (im.width * 2, im.height * 2))
    ImageDraw.Draw(mask).polygon(
        [(round(2 * x), round(2 * y)) for x, y in pts], fill=255
    )
    mask = mask.resize(im.size, Image.Resampling.LANCZOS)
    if mask.getbbox() is None:
        raise ValueError("Mask kosong")
    im.putalpha(mask)
    im = ImageOps.expand(im.crop(mask.getbbox()), 8, (0, 0, 0, 0))
    if out.exists():
        raise FileExistsError(out)
    im.save(out, format="PNG")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ["image", "polygon", "out"]:
        p.add_argument(name, type=Path)
    a = p.parse_args()
    cutout(a.image, a.polygon, a.out)
