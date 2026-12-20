"""Animated SVG backgrounds for the profile artwork (standard library only, shared by animate.py and update_activity.py).

scene() returns (defs, css, body) strings for a drifting-glass-shard, moving-halftone, glowing-moon wallpaper like the portfolio's.
Everything is CSS animation, which GitHub shows inside an <img>; a reduced-motion rule stops it all.
"""
import random

RM = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def scene(w, h, *, base=True, moon=None, band=None, shards=10, seed=1, strength=1.0):
    """moon=(cx, cy, r); band=(skew_deg, y, height, strip_y, strip_h) in the unskewed frame, centred on x = w/2."""
    r = random.Random(seed)
    defs = ('<linearGradient id="bgg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".55" stop-color="#05235e"/><stop offset="1" stop-color="#0a4ab8"/></linearGradient>'
            '<radialGradient id="glw"><stop offset="0" stop-color="#78dcff" stop-opacity=".55"/><stop offset="1" stop-color="#78dcff" stop-opacity="0"/></radialGradient>'
            '<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="3" fill="#000"/></pattern>')
    css = (f"@keyframes blob{{from{{transform:translateX(0)}}to{{transform:translateX({-w * .22:.0f}px)}}}}"
           "@keyframes dots{to{transform:translate(14px,14px)}}"
           "@keyframes drift{from{transform:translate(0,0) rotate(0)}to{transform:translate(var(--dx),var(--dy)) rotate(var(--rot))}}"
           "@keyframes pulse{from{transform:scale(.85);opacity:.35}to{transform:scale(1.25);opacity:.85}}"
           "@keyframes spin{to{transform:rotate(360deg)}}@keyframes spinr{to{transform:rotate(-360deg)}}"
           "@keyframes slide{from{transform:translateX(-45px)}to{transform:translateX(45px)}}"
           ".blob{animation:blob 11s ease-in-out infinite alternate}.dots{animation:dots 5s linear infinite}"
           ".shard{transform-box:fill-box;transform-origin:center;animation:drift var(--t) linear infinite;animation-delay:var(--d)}"
           ".gl{transform-box:fill-box;transform-origin:center;animation:pulse 4s ease-in-out infinite alternate}"
           ".slide{animation:slide 12s ease-in-out infinite alternate}" + RM)
    body = f'<rect width="{w}" height="{h}" fill="url(#bgg)"/>\n' if base else ""
    body += f'<ellipse class="blob" cx="{w * .85:.0f}" cy="{h * .2:.0f}" rx="{w * .3:.0f}" ry="{h * .7:.0f}" fill="url(#glw)" opacity="{.8 * strength:.2f}"/>\n'
    body += f'<g class="dots" opacity="{.12 * strength:.2f}"><rect x="-14" y="-14" width="{w + 28}" height="{h + 28}" fill="url(#dots)"/></g>\n'
    for _ in range(shards):
        s = r.uniform(8, 34) * min(1, h / 300 + .5)
        x, y = r.uniform(0, w), h + 40
        pts = " ".join(f"{x + px * s:.1f},{y + py * s:.1f}" for px, py in [(-1, -.3), (.2, -.8), (1, .4), (-.4, .7)])
        t = r.uniform(14, 30)
        body += (f'<polygon class="shard" points="{pts}" fill="#78c8ff" fill-opacity="{.16 * strength:.2f}" stroke="#bfe1ff" stroke-opacity="{.4 * strength:.2f}" '
                 f'style="--t:{t:.1f}s;--d:-{r.uniform(0, t):.1f}s;--dx:{r.uniform(-90, 90):.0f}px;--dy:{-(h + 120)}px;--rot:{r.choice([-1, 1]) * r.uniform(120, 360):.0f}deg"/>\n')
    if moon:
        cx, cy, mr = moon
        body += (f'<circle class="gl" cx="{cx}" cy="{cy}" r="{mr * 2.6:.0f}" fill="url(#glw)"/>\n'
                 f'<circle cx="{cx}" cy="{cy}" r="{mr * 4.1:.0f}" fill="none" stroke="#a0ebff" stroke-opacity=".3" stroke-width="2"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="{mr * 3.0:.0f}" fill="none" stroke="#a0ebff" stroke-opacity=".22" stroke-width="2"/>\n'
                 f'<g style="transform-origin:{cx}px {cy}px;animation:spin 60s linear infinite"><circle cx="{cx}" cy="{cy}" r="{mr * 1.6:.0f}" fill="none" stroke="#cfe9ff" stroke-opacity=".55" stroke-width="2" stroke-dasharray="2 10"/></g>'
                 f'<g style="transform-origin:{cx}px {cy}px;animation:spinr 90s linear infinite"><circle cx="{cx}" cy="{cy}" r="{mr * 2.1:.0f}" fill="none" stroke="#8cc4ff" stroke-opacity=".5" stroke-width="3" stroke-dasharray="18 34"/></g>\n'
                 f'<circle cx="{cx}" cy="{cy}" r="{mr}" fill="#d8f6ff"/>\n')
    if band:
        sk, by, bh, sy, sh = band
        body += (f'<g transform="translate({w / 2:.0f} 0) skewY({sk}) translate({-w / 2:.0f} 0)"><g class="slide">'
                 f'<rect x="-120" y="{by}" width="{w + 240}" height="{bh}" fill="#2160f0"/><rect x="-120" y="{sy}" width="{w + 240}" height="{sh}" fill="#04122f"/></g></g>\n')
    return defs, css, body
