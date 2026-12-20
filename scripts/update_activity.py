"""Refreshes the profile's generated parts from the account's public GitHub data:
the "latest pushes" list in README.md, and the two cards assets/stats.svg and assets/languages.svg.

Standard library only. Run by .github/workflows/activity.yml, or by hand:
    GITHUB_TOKEN=... python3 scripts/update_activity.py
    python3 scripts/update_activity.py --events events.json --repos repos.json   # use saved responses instead of the network
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from html import escape

USER = "KCarnage1"
SELF = f"{USER}/{USER}"
START, END = "<!-- ACTIVITY:START -->", "<!-- ACTIVITY:END -->"
LIMIT = 5


def api(path):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-activity",
                 **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {})},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def clean(text, n=72):
    text = re.sub(r"\s+", " ", text.splitlines()[0] if text else "").strip()
    text = re.sub(r"([\\`*_{}\[\]<>|])", r"\\\1", text)
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def message_of(event):
    """Push events no longer carry their commits, only the new head sha, so the message is fetched. Old-style events still work."""
    commits = event.get("payload", {}).get("commits") or []
    if commits:
        return commits[-1].get("message", "")
    head = event.get("payload", {}).get("head")
    if not head:
        return ""
    try:
        return api(f"/repos/{event['repo']['name']}/commits/{head}")["commit"]["message"]
    except Exception:
        return ""


def lines(events):
    out, seen = [], set()
    for e in events[:40]:
        if e.get("type") != "PushEvent" or e["repo"]["name"] == SELF:
            continue
        msg = message_of(e)
        if not msg:
            continue
        repo = e["repo"]["name"]
        key = (repo, msg)
        if key in seen:
            continue
        seen.add(key)
        when = datetime.fromisoformat(e["created_at"].replace("Z", "+00:00")).astimezone(timezone.utc).strftime("%b %d")
        out.append(f"- **[{repo.split('/', 1)[1]}](https://github.com/{repo})** · {clean(msg)} · {when}")
        if len(out) == LIMIT:
            break
    return out


FONT = "Impact, 'Arial Narrow Bold', 'Arial Black', Arial, sans-serif"
BODY = "'Segoe UI', Helvetica, Arial, sans-serif"
ANIM = ("@keyframes grow{from{transform:scaleX(0)}}@keyframes rise{from{opacity:0;transform:translateY(6px)}}"
        ".bar{transform-box:fill-box;transform-origin:left;animation:grow 1.1s cubic-bezier(.2,.8,.2,1) both}"
        ".num{animation:rise .8s ease-out both}@media (prefers-reduced-motion: reduce){*{animation:none!important}}")
SHADES = ["#2160f0", "#4a8bff", "#6fb0ff", "#8cc4ff", "#5ce1ff", "#a9d8ff"]


def card(width, height, title, label, inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">\n'
            f'  <title>{escape(label)}</title>\n'
            f'  <style>{ANIM}</style>\n'
            f'  <rect x="6" y="6" width="{width - 6}" height="{height - 6}" fill="#2160f0"/>\n'
            f'  <rect x="0" y="0" width="{width - 6}" height="{height - 6}" fill="#04122f"/>\n'
            f'  <rect x="0" y="0" width="{width - 6}" height="34" fill="#071a3d"/>\n'
            f'  <text x="16" y="24" fill="#8cc4ff" font-family="{FONT}" font-size="17" letter-spacing="1.5">{escape(title.upper())}</text>\n'
            f'{inner}</svg>\n')


def stats_svg(repos):
    mine = [r for r in repos if not r.get("fork")]
    langs = {}
    for r in mine:
        for k, v in (r.get("languages") or {}).items():
            langs[k] = langs.get(k, 0) + v
    kb = sum(langs.values()) / 1024
    size = f"{kb / 1024:.1f} MB" if kb >= 1024 else f"{kb:.0f} KB"
    items = [(str(len(mine)), "public repos"), (str(len(langs)), "languages"), (size, "of code")]
    inner = ""
    for i, (big, small) in enumerate(items):
        x = 16 + i * 118
        inner += (f'  <text class="num" style="animation-delay:{i * .2:.1f}s" x="{x}" y="92" fill="#eaf4ff" font-family="{FONT}" font-size="31">{escape(big)}</text>\n'
                  f'  <text class="num" style="animation-delay:{i * .2 + .1:.1f}s" x="{x}" y="116" fill="#aac0e2" font-family="{BODY}" font-size="13" font-weight="600">{escape(small)}</text>\n')
    pushed = max((r.get("pushed_at") or "" for r in mine), default="")
    if pushed:
        d = datetime.fromisoformat(pushed.replace("Z", "+00:00")).strftime("%b %d, %Y")
        inner += f'  <text x="16" y="150" fill="#6fb0ff" font-family="{BODY}" font-size="12">Last push to any repo: {escape(d)}</text>\n'
    return card(400, 168, "GitHub at a glance", f"{len(mine)} public repositories, {len(langs)} languages, {size} of code", inner)


def languages_svg(repos):
    langs = {}
    for r in repos:
        if r.get("fork"):
            continue
        for k, v in (r.get("languages") or {}).items():
            langs[k] = langs.get(k, 0) + v
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    h = 56 + len(top) * 26
    inner = ""
    for i, (name, n) in enumerate(top):
        y = 58 + i * 26
        pct = n * 100 / total
        w = max(3, round(pct / 100 * 210))
        inner += (f'  <text x="16" y="{y + 12}" fill="#eaf4ff" font-family="{BODY}" font-size="13" font-weight="600">{escape(name)}</text>\n'
                  f'  <rect class="bar" style="animation-delay:{i * .12:.2f}s" x="110" y="{y}" width="{w}" height="14" fill="{SHADES[i % len(SHADES)]}"/>\n'
                  f'  <text class="num" style="animation-delay:{i * .12 + .6:.2f}s" x="{110 + w + 8}" y="{y + 12}" fill="#aac0e2" font-family="{BODY}" font-size="12">{pct:.1f}%</text>\n')
    label = "Most used languages: " + ", ".join(f"{n} {v * 100 / total:.0f}%" for n, v in top)
    return card(400, h + 8, "Most used languages", label, inner)


def fetch_repos():
    out = []
    for r in api(f"/users/{USER}/repos?per_page=100&type=owner"):
        try:
            r["languages"] = api(f"/repos/{r['full_name']}/languages")
        except Exception:
            r["languages"] = {}
        out.append(r)
    return out


def main():
    args = sys.argv[1:]
    arg = lambda k: args[args.index(k) + 1] if k in args else None
    events = json.load(open(arg("--events"))) if arg("--events") else api(f"/users/{USER}/events/public?per_page=100")
    repos = json.load(open(arg("--repos"))) if arg("--repos") else fetch_repos()
    body = lines(events) or ["- Nothing pushed to my public repos recently. The projects above are the best place to look."]
    text = open("README.md", encoding="utf-8").read()
    if START not in text or END not in text:
        sys.exit("markers not found in README.md")
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: START + "\n" + "\n".join(body) + "\n" + END, text, flags=re.S)
    changed = new != text
    if changed:
        open("README.md", "w", encoding="utf-8").write(new)
    for path, svg in (("assets/stats.svg", stats_svg(repos)), ("assets/languages.svg", languages_svg(repos))):
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
        if old != svg:
            open(path, "w", encoding="utf-8").write(svg)
            changed = True
    print("updated" if changed else "no change")


if __name__ == "__main__":
    main()
