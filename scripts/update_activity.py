"""Refreshes the "latest activity" list in README.md from the account's public GitHub events.

Standard library only. Run by .github/workflows/activity.yml, or by hand:
    GITHUB_TOKEN=... python3 scripts/update_activity.py
    python3 scripts/update_activity.py --events sample.json   # use a saved response instead of the network
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone

USER = "KCarnage1"
SELF = f"{USER}/{USER}"          # the profile repo itself: its own commits are only this script's, so they are skipped
START, END = "<!-- ACTIVITY:START -->", "<!-- ACTIVITY:END -->"
LIMIT = 5


def fetch():
    req = urllib.request.Request(
        f"https://api.github.com/users/{USER}/events/public?per_page=100",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-activity",
                 **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {})},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def clean(text, n=72):
    text = re.sub(r"\s+", " ", text.splitlines()[0] if text else "").strip()
    text = re.sub(r"([\\`*_{}\[\]<>|])", r"\\\1", text)      # keep commit text from being read as markdown or HTML
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def lines(events):
    out, seen = [], set()
    for e in events:
        if e.get("type") != "PushEvent":
            continue
        repo = e["repo"]["name"]
        if repo == SELF:
            continue
        commits = e.get("payload", {}).get("commits") or []
        if not commits:
            continue
        msg = commits[-1].get("message", "")
        key = (repo, msg)
        if key in seen:
            continue
        seen.add(key)
        when = datetime.fromisoformat(e["created_at"].replace("Z", "+00:00")).astimezone(timezone.utc).strftime("%b %d")
        short = repo.split("/", 1)[1]
        out.append(f"- **[{short}](https://github.com/{repo})** · {clean(msg)} · {when}")
        if len(out) == LIMIT:
            break
    return out


def main():
    args = sys.argv[1:]
    events = json.load(open(args[args.index("--events") + 1])) if "--events" in args else fetch()
    body = lines(events) or ["- Nothing pushed to my public repos recently. The projects above are the best place to look."]
    path = "README.md"
    text = open(path, encoding="utf-8").read()
    if START not in text or END not in text:
        sys.exit("markers not found in README.md")
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), START + "\n" + "\n".join(body) + "\n" + END, text, flags=re.S)
    if new != text:
        open(path, "w", encoding="utf-8").write(new)
        print("README.md updated")
    else:
        print("no change")


if __name__ == "__main__":
    main()
