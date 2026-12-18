#!/usr/bin/env python3
"""Build Line 22 Traffic Control SVGs from GitHub contribution history.

Fetches the public contribution calendar for a user and redraws it as a
signal-box / traffic-control diagram: seven parallel tracks (one per weekday),
a departure list of the heaviest days, and an inspection train that runs
along the most recent week.

Usage:
  python scripts/generate_contributions.py --user ehjw22 --out-dir assets

If GITHUB_TOKEN is set, uses the GitHub GraphQL API. Otherwise scrapes
https://github.com/users/<user>/contributions (no auth, public calendars only).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

FONT = "-apple-system,'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
GRAPHQL_URL = "https://api.github.com/graphql"
SCRAPE_URL = "https://github.com/users/{user}/contributions"
UA = "Line22-TrafficControl/1.0 (profile readme generator; +https://github.com/ehjw22)"

THEMES = {
    "dark": {
        "bg": "#0C0E12",
        "panel": "#14171D",
        "stroke": "#2A2E36",
        "cream": "#F3EDE0",
        "muted": "#A89F8D",
        "line22": "#F2B33D",
        "ok": "#3DDA8A",
        "track": "#1C212B",
        "levels": ["#1C212B", "#3B3416", "#7A6410", "#C4841A", "#F2B33D"],
        "train": "#F3EDE0",
        "train_ink": "#0C0E12",
        "today": "#6EA0FF",
    },
    "light": {
        "bg": "#F3EFE6",
        "panel": "#FFFcf6",
        "stroke": "#C9C1B0",
        "cream": "#1A1D23",
        "muted": "#5E584C",
        "line22": "#D4890E",
        "ok": "#1A8F55",
        "track": "#E2D9C6",
        "levels": ["#E2D9C6", "#F0E0A8", "#E5C35A", "#D4890E", "#8A5A08"],
        "train": "#1A1D23",
        "train_ink": "#FFFcf6",
        "today": "#2F62D9",
    },
}

WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def iso_date(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


# ---------------------------------------------------------------------------
# Fetchers
# ---------------------------------------------------------------------------

def fetch_graphql(user: str, token: str) -> list[dict]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
            contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
                weekday
              }
            }
          }
        }
      }
    }
    """
    body = json.dumps({"query": query, "variables": {"login": user}}).encode()
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "User-Agent": UA,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    user_data = data["data"]["user"]
    if not user_data:
        raise RuntimeError(f"GitHub user not found: {user}")
    days = []
    for week in user_data["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for d in week["contributionDays"]:
            days.append({"date": d["date"], "count": int(d["contributionCount"])})
    return days


def fetch_scrape(user: str) -> list[dict]:
    url = SCRAPE_URL.format(user=user)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8", "replace")
    # data-date / id / data-level may appear in any order
    cells = re.findall(
        r"<td([^>]*class=\"[^\"]*ContributionCalendar-day[^\"]*\"[^>]*)>",
        html,
    )
    if not cells:
        cells = re.findall(
            r"<td([^>]*ContributionCalendar-day[^>]*)>",
            html,
        )
    recs = []
    for attrs in cells:
        date = re.search(r'data-date="([^"]+)"', attrs)
        cid = re.search(r'\sid="([^"]+)"', attrs)
        level = re.search(r'data-level="(\d+)"', attrs)
        if not (date and cid and level):
            continue
        recs.append({"date": date.group(1), "id": cid.group(1)})
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', html))
    out = []
    for r in recs:
        text = tips.get(r["id"], "").strip()
        m = re.search(r"(\d+)\s+contribution", text, re.I)
        n = int(m.group(1)) if m else 0
        out.append({"date": r["date"], "count": n})
    if not out:
        raise RuntimeError("Could not parse contribution calendar HTML; GitHub may have changed markup.")
    return out


def levels_from_counts(days: list[dict]) -> list[dict]:
    """GitHub-like quartile levels, ignoring zeros."""
    nonzero = sorted(d["count"] for d in days if d["count"] > 0)
    if not nonzero:
        cuts = (1, 2, 3, 4)
    else:
        def q(p):
            i = min(len(nonzero) - 1, max(0, int(round((len(nonzero) - 1) * p))))
            return max(1, nonzero[i])
        cuts = (q(0.25), q(0.50), q(0.75), q(0.90))
        # ensure strictly increasing
        cuts = list(cuts)
        for i in range(1, 4):
            if cuts[i] <= cuts[i - 1]:
                cuts[i] = cuts[i - 1] + 1
        cuts = tuple(cuts)

    def level(n):
        if n <= 0:
            return 0
        if n <= cuts[0]:
            return 1
        if n <= cuts[1]:
            return 2
        if n <= cuts[2]:
            return 3
        return 4

    out = []
    for d in days:
        rec = dict(d)
        rec["level"] = level(d["count"])
        out.append(rec)
    return out


def load_days(user: str, token: str | None, from_json: Path | None) -> list[dict]:
    if from_json:
        data = json.loads(from_json.read_text())
        days = data["days"] if isinstance(data, dict) and "days" in data else data
        print(f"loaded {len(days)} days from {from_json}", file=sys.stderr)
        return levels_from_counts(days)
    if token:
        try:
            days = fetch_graphql(user, token)
            print(f"fetched {len(days)} days via GraphQL", file=sys.stderr)
            return levels_from_counts(days)
        except Exception as exc:
            print(f"GraphQL failed ({exc}); falling back to scrape", file=sys.stderr)
    days = fetch_scrape(user)
    print(f"fetched {len(days)} days via public contributions page", file=sys.stderr)
    return levels_from_counts(days)


# ---------------------------------------------------------------------------
# SVG
# ---------------------------------------------------------------------------

def build_traffic(days: list[dict], theme: str, user: str, generated: dt.date) -> str:
    t = THEMES[theme]
    days = sorted(days, key=lambda d: d["date"])
    # Pad to Sunday start / Saturday end so the grid is rectangular
    first = iso_date(days[0]["date"])
    last = iso_date(days[-1]["date"])
    # GitHub weeks start on Sunday
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    end = last + dt.timedelta(days=(5 - last.weekday()) % 7)

    by_date = {d["date"]: d for d in days}
    grid = []
    cur = start
    while cur <= end:
        rec = by_date.get(cur.isoformat(), {"date": cur.isoformat(), "count": 0, "level": 0})
        grid.append(rec)
        cur += dt.timedelta(days=1)
    weeks = len(grid) // 7
    grid = grid[: weeks * 7]

    total = sum(d["count"] for d in days)
    active = sum(1 for d in days if d["count"] > 0)
    busiest = sorted((d for d in days if d["count"] > 0), key=lambda d: (-d["count"], d["date"]))[:7]

    # Current streak ending at last day with data (or today if present)
    streak = 0
    for d in reversed(days):
        if d["count"] <= 0:
            break
        streak += 1

    # Layout
    # Left: stats + special workings (busiest departures)
    # Right: the 7-track yard
    W, H = 1200, 420
    left_w = 280
    margin_l = left_w + 36
    margin_t = 78
    margin_r = 28
    margin_b = 48
    cell = (W - margin_l - margin_r) / max(1, weeks)
    row_h = 28
    cell_w = max(3.0, cell - 2)
    cell_h = 16

    # Month labels
    month_labels = []
    last_month = None
    for w in range(weeks):
        d = iso_date(grid[w * 7]["date"])
        if d.month != last_month:
            last_month = d.month
            x = margin_l + w * cell
            month_labels.append((x, d.strftime("%b")))

    # Tracks + cells
    body = []
    # header
    body.append(f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>')
    body.append(f'<text x="28" y="30" font-family="{FONT}" font-size="11" letter-spacing="2.5" font-weight="700" fill="{t["line22"]}">LINE 22  ·  TRAFFIC CONTROL</text>')
    body.append(f'<text x="28" y="50" font-family="{FONT}" font-size="13" fill="{t["muted"]}">{escape(user)}  ·  last 12 months  ·  drawn {generated.isoformat()}</text>')
    body.append(f'<text x="{W-28}" y="30" text-anchor="end" font-family="{FONT}" font-size="11" letter-spacing="1.5" fill="{t["muted"]}">MOVEMENTS</text>')
    body.append(f'<text x="{W-28}" y="52" text-anchor="end" font-family="{FONT}" font-size="22" font-weight="700" fill="{t["cream"]}">{total:,}</text>')

    # Left panel: special workings
    body.append(f'<text x="28" y="88" font-family="{FONT}" font-size="10" letter-spacing="2" font-weight="700" fill="{t["muted"]}">SPECIAL WORKINGS</text>')
    y = 112
    if not busiest:
        body.append(f'<text x="28" y="{y}" font-family="{FONT}" font-size="12" fill="{t["muted"]}">No recorded movements.</text>')
    for d in busiest:
        when = iso_date(d["date"])
        date = f"{when.day} {when.strftime('%b %Y')}"
        n = d["count"]
        # mini train whose length scales with count (1 car per 4 commits, min 1 max 6)
        cars = max(1, min(6, (n + 3) // 4))
        body.append(f'<text x="28" y="{y}" font-family="{MONO}" font-size="12" fill="{t["cream"]}">{date}</text>')
        body.append(f'<text x="150" y="{y}" font-family="{MONO}" font-size="12" font-weight="700" fill="{t["line22"]}">{n:>2}</text>')
        tx = 178
        # locomotive + cars
        body.append(f'<rect x="{tx}" y="{y-11}" width="14" height="10" rx="2" fill="{t["line22"]}"/>')
        tx += 15
        for _ in range(cars):
            body.append(f'<rect x="{tx}" y="{y-10}" width="11" height="8" rx="1.2" fill="{t["levels"][min(4, d["level"])]}" stroke="{t["line22"]}" stroke-width="0.6"/>')
            tx += 12
        y += 22

    body.append(f'<text x="28" y="330" font-family="{FONT}" font-size="10" letter-spacing="2" font-weight="700" fill="{t["muted"]}">IN SERVICE</text>')
    body.append(f'<text x="28" y="354" font-family="{FONT}" font-size="13" fill="{t["cream"]}">{active} days in service</text>')
    body.append(f'<text x="28" y="374" font-family="{FONT}" font-size="13" fill="{t["cream"]}">Current run  ·  {streak} day{"s" if streak != 1 else ""}</text>')

    # Month labels over the yard
    for x, label in month_labels:
        body.append(f'<text x="{x}" y="72" font-family="{FONT}" font-size="10" fill="{t["muted"]}">{label}</text>')

    today = generated.isoformat()
    for r in range(7):
        yy = margin_t + r * row_h
        body.append(f'<text x="{margin_l - 8}" y="{yy + 12}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t["muted"]}">{WEEKDAYS[r]}</text>')
        # track
        body.append(
            f'<line x1="{margin_l}" y1="{yy + 8}" x2="{W - margin_r}" y2="{yy + 8}" '
            f'stroke="{t["track"]}" stroke-width="6" stroke-linecap="round"/>'
        )
        for w in range(weeks):
            rec = grid[w * 7 + r]
            x = margin_l + w * cell
            color = t["levels"][rec["level"]]
            is_today = rec["date"] == today
            if rec["count"] == 0 and not is_today:
                # a sleeper / unlit block, slightly smaller
                body.append(
                    f'<rect x="{x}" y="{yy + 1}" width="{cell_w}" height="{cell_h}" rx="2" fill="{t["levels"][0]}"/>'
                )
            else:
                body.append(
                    f'<rect x="{x}" y="{yy + 1}" width="{cell_w}" height="{cell_h}" rx="2" fill="{color}">'
                    f'<title>{rec["date"]}: {rec["count"]} contribution{"s" if rec["count"] != 1 else ""}</title>'
                    f"</rect>"
                )
            if is_today:
                body.append(
                    f'<rect x="{x-1}" y="{yy}" width="{cell_w+2}" height="{cell_h+2}" rx="2.5" '
                    f'fill="none" stroke="{t["today"]}" stroke-width="1.4">'
                    f'<animate attributeName="stroke-opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/>'
                    f"</rect>"
                )

    # Inspection train along the most recent week that has any activity, else last week
    inspect_week = weeks - 1
    for w in range(weeks - 1, -1, -1):
        if any(grid[w * 7 + r]["count"] > 0 for r in range(7)):
            inspect_week = w
            break
    x0 = margin_l + inspect_week * cell + cell_w / 2
    y_top = margin_t + 8
    y_bot = margin_t + 6 * row_h + 8
    path = f"M {x0:.1f},{y_top:.1f} L {x0:.1f},{y_bot:.1f}"
    body.append(f'<path id="{theme}-inspect" d="{path}" fill="none"/>')
    body.append(f'''
    <g>
      <rect x="-8" y="-6" width="16" height="12" rx="3" fill="{t["train"]}" stroke="{t["train_ink"]}" stroke-width="1"/>
      <rect x="-5" y="-3" width="4" height="4" rx="0.6" fill="{t["train_ink"]}"/>
      <rect x="1" y="-3" width="4" height="4" rx="0.6" fill="{t["train_ink"]}"/>
      <animateMotion dur="6s" repeatCount="indefinite" rotate="auto">
        <mpath href="#{theme}-inspect"/>
      </animateMotion>
    </g>''')

    # Footer key
    body.append(f'<text x="{margin_l}" y="{H-18}" font-family="{FONT}" font-size="10" fill="{t["muted"]}">Track lamps  ·  darker / dimmer is a quiet day, amber is a heavy one  ·  the inspection car walks the latest week in service</text>')
    kx = W - 28 - 5 * 16
    body.append(f'<text x="{kx - 8}" y="{H-18}" text-anchor="end" font-family="{FONT}" font-size="10" fill="{t["muted"]}">Less</text>')
    for i, c in enumerate(t["levels"]):
        body.append(f'<rect x="{kx + i*16}" y="{H-28}" width="13" height="13" rx="2" fill="{c}"/>')
    body.append(f'<text x="{kx + 5*16 + 4}" y="{H-18}" font-family="{FONT}" font-size="10" fill="{t["muted"]}">More</text>')

    return (
        f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" role="img" '
        f'aria-label="Traffic control diagram of {escape(user)}\'s GitHub contributions over the last 12 months, {total} movements.">\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", default=os.environ.get("GITHUB_USERNAME", "ehjw22"))
    parser.add_argument("--out-dir", default=str(Path(__file__).resolve().parents[1] / "assets"))
    parser.add_argument("--from-json", type=Path, default=None, help="Use a saved calendar instead of fetching.")
    parser.add_argument("--date", default=None, help="Override generated-on date (YYYY-MM-DD).")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    days = load_days(args.user, token, args.from_json)
    generated = iso_date(args.date) if args.date else dt.date.today()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        svg = build_traffic(days, theme, args.user, generated)
        path = out_dir / f"traffic-{theme}.svg"
        path.write_text(svg)
        print(f"wrote {path} ({path.stat().st_size} bytes)")
    total = sum(d["count"] for d in days)
    ds = sorted(d["date"] for d in days)
    print(f"total contributions: {total}  days: {len(days)}  range: {ds[0]} → {ds[-1]}")


if __name__ == "__main__":
    main()
