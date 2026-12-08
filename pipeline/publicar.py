"""Arma publish/ID/: las láminas en JPG (01.jpg...), caption.txt y alt_text.txt.

Uso (desde la raíz del repo): python3 pipeline/publicar.py ID
"""
import json, sys
from pathlib import Path
from PIL import Image
pid = sys.argv[1]
post = json.load(open(f"posts/{pid}.json", encoding="utf-8"))
src, dst = Path(f"out/{pid}"), Path(f"publish/{pid}")
dst.mkdir(parents=True, exist_ok=True)
for p in sorted(src.glob("[0-9][0-9].png")):
    Image.open(p).convert("RGB").save(dst / f"{p.stem}.jpg", quality=88)
(dst / "caption.txt").write_text(post["caption"] + "\n", encoding="utf-8")
(dst / "alt_text.txt").write_text("".join(f"{i}. {t}\n" for i, t in enumerate(post["alt_text"], 1)), encoding="utf-8")
print(sorted(x.name for x in dst.iterdir()), len(post["caption"]), "caracteres")
