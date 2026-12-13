#!/usr/bin/env python3
"""
check_upstream.py — compare the component pins in SKILL.md against the latest
upstream releases.

Every stale-guidance incident in this skill's history started the same way: a
component shipped a release and nobody noticed for weeks. This turns that into
a scheduled job.

Usage:
    python3 check_upstream.py            # human-readable report
    python3 check_upstream.py --json     # machine-readable, for CI

Exit codes:
    0  every pin current
    1  at least one pin is behind upstream
    2  could not reach the GitHub API

Set GITHUB_TOKEN in the environment to avoid the 60 req/h anonymous rate limit.
"""

import json
import os
import re
import sys
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # skill root, one level up

# metadata key in SKILL.md  ->  (owner/repo, human name)
COMPONENTS = {
    "bubble_card":       ("Clooos/Bubble-Card",                     "Bubble Card"),
    "bubble_card_tools": ("Clooos/Bubble-Card-Tools",               "Bubble Card Tools"),
    "streamline_card":   ("brunosabot/streamline-card",             "Streamline Card"),
    "sidebar_card":      ("DBuit/sidebar-card",                     "Sidebar Card"),
    "mushroom":          ("piitaya/lovelace-mushroom",              "Mushroom"),
    "advanced_history":  ("andyblac/Advanced-History-Integration",  "Advanced History"),
    # SGCC moved from v4.xx to calendar tags (v2026.12.1) and has shipped
    # readable source since then, so it is pinned like everything else.
    "sgcc":              ("cataseven/Statistics-Graph-Chart-Card",  "Statistics Graph Chart Card"),
}


def read_pins():
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"(?ms)^metadata:\n(.*?)^---", text)
    if not m:
        print("Could not find the metadata block in SKILL.md", file=sys.stderr)
        sys.exit(2)
    pins = {}
    for line in m.group(1).splitlines():
        mm = re.match(r'\s*([a-z_]+):\s*"?([^"#\s]+)"?', line)
        if mm:
            pins[mm.group(1)] = mm.group(2)
    return pins


def version_key(tag):
    """Sortable key for a release tag: v4.09 < v2026.12.2, 0.1.9.9 < 0.2.0.
    Pre-releases (anything after the numeric part, e.g. -beta.3) sort below
    the release they precede and are never reported as 'latest'."""
    v = normalise(tag)
    m = re.match(r"(\d+(?:\.\d+)*)(.*)$", v)
    if not m:
        return None
    nums = tuple(int(x) for x in m.group(1).split("."))
    return nums, m.group(2) == ""


def _get(url, headers):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def latest_release(repo):
    """Highest stable version among the latest GitHub Release and the repo's
    tags. Neither source alone is enough: some repos tag without publishing
    Releases, and the tags endpoint is not sorted by version — after SGCC's
    switch to calendar tags, the first tag returned could be v4.09."""
    headers = {"Accept": "application/vnd.github+json",
               "User-Agent": "ha-bubble-skill-upstream-check"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    candidates = {}   # tag -> release date ("" when only a tag)
    for url in (f"https://api.github.com/repos/{repo}/releases/latest",
                f"https://api.github.com/repos/{repo}/tags?per_page=100"):
        try:
            data = _get(url, headers)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                raise RuntimeError("GitHub API rate limit — set GITHUB_TOKEN")
            continue
        except Exception:
            continue
        if isinstance(data, dict) and data.get("tag_name"):
            candidates[data["tag_name"]] = (data.get("published_at") or "")[:10]
        elif isinstance(data, list):
            for t in data:
                candidates.setdefault(t.get("name", ""), "")

    stable = [(version_key(t), t) for t in candidates if version_key(t)]
    stable = [(k, t) for k, t in stable if k[1]]
    if not stable:
        return None, ""
    best = max(stable)[1]
    return best, candidates[best]


def normalise(v):
    return re.sub(r"^v", "", (v or "").strip())


def main():
    as_json = "--json" in sys.argv
    pins = read_pins()
    rows, behind = [], []

    for key, (repo, label) in COMPONENTS.items():
        pinned = pins.get(key)
        if not pinned:
            rows.append((label, "—", "not pinned", "MISSING"))
            continue
        try:
            latest, date = latest_release(repo)
        except RuntimeError as e:
            print(e, file=sys.stderr)
            sys.exit(2)
        if not latest:
            rows.append((label, pinned, "unknown", "UNREACHABLE"))
            continue
        status = "current" if normalise(latest) == normalise(pinned) else "BEHIND"
        if status == "BEHIND":
            behind.append((label, pinned, normalise(latest), date))
        rows.append((label, pinned, normalise(latest) + (f" ({date})" if date else ""), status))

    if as_json:
        print(json.dumps({
            "behind": [{"component": b[0], "pinned": b[1],
                        "latest": b[2], "released": b[3]} for b in behind],
            "rows": [{"component": r[0], "pinned": r[1],
                      "latest": r[2], "status": r[3]} for r in rows],
        }, indent=2))
    else:
        width = max(len(r[0]) for r in rows)
        print(f"{'component'.ljust(width)}  {'pinned':<12} {'latest':<24} status")
        print("-" * (width + 48))
        for label, pinned, latest, status in rows:
            print(f"{label.ljust(width)}  {pinned:<12} {latest:<24} {status}")
        if behind:
            print("\nAction needed — scan the source tree, not just the release "
                  "notes:\n")
            for label, pinned, latest, date in behind:
                print(f"  {label}: {pinned} -> {latest}"
                      + (f" (released {date})" if date else ""))
            print("\nSee CHANGELOG.md, 'Standing check', for the per-release "
                  "verification list.")

    return 1 if behind else 0


if __name__ == "__main__":
    sys.exit(main())
