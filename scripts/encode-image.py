#!/usr/bin/env python3
"""Prepare one still (design / photo) for the site — the image counterpart of encode.sh.

  thumb.<hash>.jpg   800px on the long side — the mosaic tile
  image.<hash>.jpg   2048px on the long side — opens full size in the player

Colour profile is kept, EXIF rotation applied. Files go to media-out/work/<id>/
and a work.json snippet is printed. Then: python3 scripts/b2_upload.py media-out

  python3 scripts/encode-image.py ~/Artes/Yamal.jpg art-yamal
"""
import hashlib, json, math, os, sys
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
NAMED = {"9:16": 9 / 16, "2:3": 2 / 3, "4:5": 4 / 5, "1:1": 1, "5:4": 5 / 4, "3:2": 3 / 2, "16:9": 16 / 9}

def fmt(w, h):
    r = w / h
    name, v = min(NAMED.items(), key=lambda kv: abs(math.log(kv[1] / r)))
    if abs(math.log(v / r)) < 0.03: return name
    g = math.gcd(w, h)
    return f"{w // g}:{h // g}"

def save(im, long_side, icc):
    im = im.copy()
    im.thumbnail((long_side, long_side), Image.LANCZOS)
    buf = BytesIO()
    im.save(buf, "JPEG", quality=84, progressive=True, optimize=True, icc_profile=icc)
    return buf.getvalue()

def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    src, id_ = Path(sys.argv[1]), sys.argv[2]
    if not id_.replace("-", "").isalnum() or id_ != id_.lower(): sys.exit("id must be lowercase letters, numbers and dashes")
    im = Image.open(src)
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im).convert("RGB")
    out = ROOT / "media-out" / "work" / id_
    out.mkdir(parents=True, exist_ok=True)
    host = os.environ.get("MEDIA_HOST", "media.kelsonfilms.xyz")
    media = {}
    for key, long_side in (("thumb", 800), ("image", 2048)):
        data = save(im, long_side, icc)
        name = f"{key}.{hashlib.sha1(data).hexdigest()[:8]}.jpg"
        (out / name).write_bytes(data)
        media[key] = f"https://{host}/work/{id_}/{name}"
        print(f"→ {name}  {len(data) / 1e3:.0f} KB")
    item = {"id": id_, "section": "design", "title": {"en": "", "pt": ""}, "client": "",
            "format": fmt(*im.size), "role": {"en": "", "pt": ""}, "metrics": [], "media": media}
    print("\nPaste into \"items\" in site/data/work.json:\n" + json.dumps(item, ensure_ascii=False, indent=2) + ",")

if __name__ == "__main__":
    main()
