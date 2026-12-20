"""Builds the animated SVG versions of the profile artwork (run by hand: python3 scripts/animate.py).

Banner, section headers and project cards: the existing PNG is embedded as a JPEG and a slow light sweep runs over it; the banner
also gets a pulsing moon glow and turning clock rings. Skill badges: a sheen sweeps across each badge body. Every animation
stops for visitors who set "reduce motion". The PNG sources stay in assets/src/ so this can be re-run.
"""
import base64
import io
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"
RM = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def jpeg64(path, q=90):
    buf = io.BytesIO()
    Image.open(path).convert("RGB").save(buf, "JPEG", quality=q, optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def sweep_css(w, name="sweep", dur=7):
    # the light bar only travels for the first third of each cycle, then rests
    return (f"@keyframes {name}{{0%{{transform:translateX(-260px) skewX(-18deg)}}35%,100%{{transform:translateX({w + 260}px) skewX(-18deg)}}}}"
            f".sw{{transform-origin:0 0;animation:{name} {dur}s ease-in-out infinite}}")


SHEEN = ('<linearGradient id="sh" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
         '<stop offset=".5" stop-color="#fff" stop-opacity=".30"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')


def wrapper(src, w, h, label, delay, extra_defs="", extra_css="", extra="", clip=None):
    img = jpeg64(src)
    bar = f'<rect class="sw" x="0" y="-10" width="170" height="{h + 20}" fill="url(#sh)" style="animation-delay:{delay}s"/>'
    layer = f'<g clip-path="url(#cl)">{bar}</g>'
    clip = clip or f'<rect width="{w}" height="{h}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">\n'
            f'<title>{esc(label)}</title>\n<defs>{SHEEN}<clipPath id="cl">{clip}</clipPath>{extra_defs}</defs>\n'
            f'<style>{sweep_css(w)}{extra_css}{RM}</style>\n'
            f'<image width="{w}" height="{h}" href="data:image/jpeg;base64,{img}"/>\n{extra}{layer}\n</svg>\n')


def banner(label):
    defs = '<radialGradient id="gl"><stop offset="0" stop-color="#bfe9ff" stop-opacity=".9"/><stop offset="1" stop-color="#5ce1ff" stop-opacity="0"/></radialGradient>'
    css = ("@keyframes pulse{from{transform:scale(.85);opacity:.35}to{transform:scale(1.25);opacity:.85}}"
           "@keyframes spin{to{transform:rotate(360deg)}}@keyframes spinr{to{transform:rotate(-360deg)}}"
           ".gl{transform-box:fill-box;transform-origin:center;animation:pulse 4s ease-in-out infinite alternate}"
           ".r1{transform-origin:1024px 80px;animation:spin 60s linear infinite}.r2{transform-origin:1024px 80px;animation:spinr 90s linear infinite}")
    extra = ('<circle class="gl" cx="1024" cy="80" r="120" fill="url(#gl)"/>'
             '<g class="r1"><circle cx="1024" cy="80" r="74" fill="none" stroke="#cfe9ff" stroke-opacity=".55" stroke-width="2" stroke-dasharray="2 10"/></g>'
             '<g class="r2"><circle cx="1024" cy="80" r="98" fill="none" stroke="#8cc4ff" stroke-opacity=".5" stroke-width="3" stroke-dasharray="18 34"/></g>\n')
    clip = '<polygon points="0,228 1280,156 1280,262 0,300"/>'   # the blue band, so the sweep only lights that
    return wrapper(A / "src/banner.png", 1280, 320, label, 0, defs, css, extra, clip)


def badge(svg, delay):
    body = re.findall(r'<polygon points="([^"]+)"', svg)[1]
    h = int(re.search(r'height="(\d+)"', svg).group(1))
    w = int(re.search(r'width="(\d+)"', svg).group(1))
    add = (f'<defs>{SHEEN}<clipPath id="cl"><polygon points="{body}"/></clipPath></defs>'
           f'<style>{sweep_css(w, dur=8).replace("260px", "40px").replace(f"{w + 260}px", f"{w + 40}px")}{RM}</style>'
           f'<g clip-path="url(#cl)"><rect class="sw" x="0" y="-4" width="22" height="{h + 8}" fill="url(#sh)" style="animation-delay:{delay}s"/></g>')
    return svg.replace("</svg>", add + "\n</svg>")


def main():
    src = A / "src"
    if not src.exists():   # first run: keep the PNG originals as the editable sources
        (src / "headers").mkdir(parents=True); (src / "cards").mkdir()
        for p in [A / "banner.png", *(A / "headers").glob("*.png"), *(A / "cards").glob("*.png")]:
            p.rename(src / p.relative_to(A))
    (A / "banner.svg").write_text(banner("KCARNAGE, IT undergraduate, software and cloud, on a Persona 3 Reload style blue banner with a full moon and clock rings"))
    for i, p in enumerate(sorted((src / "headers").glob("*.png"))):
        (A / "headers" / (p.stem + ".svg")).write_text(wrapper(p, 1280, 150, p.stem.replace("-", " ").title(), 1.2 + i * 1.7))
    for i, p in enumerate(sorted((src / "cards").glob("*.png"))):
        (A / "cards" / (p.stem + ".svg")).write_text(wrapper(p, 800, 540, p.stem.replace("-", " ").title() + " project card", 0.8 + i * 2.3))
    for i, p in enumerate(sorted((A / "badges").glob("*.svg"))):
        s = re.sub(r'<defs><linearGradient id="sh".*', "", p.read_text())   # drop an earlier sheen (one line) so re-running is safe
        p.write_text(badge(s, round((i * 0.55) % 8, 2)))
    print("ok")


if __name__ == "__main__":
    sys.exit(main())
