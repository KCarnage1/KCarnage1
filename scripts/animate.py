"""Builds the profile's animated SVG artwork (run by hand: python3 scripts/animate.py; needs Pillow).

Each file is a moving background drawn in SVG (scripts/bg.py) with the lettering, plates and screenshots laid over it from the
transparent images in assets/src/ (rendered from the portfolio site), so the background moves and the words stay still.
"""
import base64
import io
from pathlib import Path

from PIL import Image

import bg

A = Path(__file__).resolve().parent.parent / "assets"


def fg(path):
    buf = io.BytesIO()
    Image.open(path).convert("RGBA").save(buf, "WEBP", quality=88, method=6)   # lossy WebP keeps the alpha and is far smaller than PNG
    return base64.b64encode(buf.getvalue()).decode()


def build(out, src, w, h, label, **scene):
    defs, css, body = bg.scene(w, h, **scene)
    out.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">\n'
                   f'<title>{label}</title>\n<defs>{defs}</defs>\n<style>{css}</style>\n{body}'
                   f'<image width="{w}" height="{h}" href="data:image/webp;base64,{fg(src)}"/>\n</svg>\n')


def main():
    s = A / "src"
    build(A / "banner.svg", s / "banner-fg.png", 1280, 320, "KCARNAGE, IT undergraduate, software and cloud, on a Persona 3 Reload style blue banner with a drifting moon wallpaper",
          moon=(1024, 80, 46), band=(-3, 190, 84, 268, 22), shards=12, seed=3)
    for i, p in enumerate(sorted((s / "headers").glob("*-fg.png"))):
        name = p.name[:-7]
        build(A / "headers" / f"{name}.svg", p, 1280, 150, name.replace("-", " ").title(), moon=(1108, 48, 22), band=(-2, 92, 34, 126, 12), shards=8, seed=10 + i)
    for i, p in enumerate(sorted((s / "cards").glob("*-fg.png"))):
        name = p.name[:-7]
        build(A / "cards" / f"{name}.svg", p, 800, 540, name.replace("-", " ").title() + " project card", moon=(742, 20, 20), shards=14, seed=20 + i)


if __name__ == "__main__":
    main()
