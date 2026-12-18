#!/usr/bin/env python3
"""Draw the last year of GitHub contributions as a cyberpunk signal log.

Seven weekday rows, one column per week. A scanner crosses the full width,
and a point walks every day in order, down a column, on to the next, then
back to the start, instead of looping inside a single column.

Usage:
  python scripts/generate_contributions.py --user ehjw22 --out-dir assets

If GITHUB_TOKEN is set, uses the GitHub GraphQL API. Otherwise scrapes
https://github.com/users/<user>/contributions (no auth, public calendars only).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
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
UA = "ehjw22-profile-readme"

THEMES = {
    "dark": {
        "bg": "#0c0e13",
        "ink": "#f4f6fb",
        "muted": "#8b93a7",
        "line": "#7ec8e3",
        "ice": "#f4f6fb",
        "levels": ["#1a2030", "#243448", "#3d6480", "#7ec8e3", "#e7f3f8"],
        "scan": "#7ec8e3",
    },
    "light": {
        "bg": "#f6f7f9",
        "ink": "#12141a",
        "muted": "#5c6578",
        "line": "#0b6f8a",
        "ice": "#12141a",
        "levels": ["#e6eaf1", "#c5d5e0", "#8fb4c6", "#3d8eaa", "#0b6f8a"],
        "scan": "#0b6f8a",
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

def _grid(days: list[dict]) -> tuple[list[dict], int]:
    """Sunday-start, Saturday-end weeks, same shape as GitHub's calendar."""
    first = iso_date(days[0]["date"])
    last = iso_date(days[-1]["date"])
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    end = last + dt.timedelta(days=(5 - last.weekday()) % 7)
    by_date = {d["date"]: d for d in days}
    grid = []
    cur = start
    while cur <= end:
        grid.append(by_date.get(cur.isoformat(), {"date": cur.isoformat(), "count": 0, "level": 0}))
        cur += dt.timedelta(days=1)
    weeks = len(grid) // 7
    return grid[: weeks * 7], weeks


def build_year(days: list[dict], theme: str, user: str, generated: dt.date) -> str:
    t = THEMES[theme]
    days = sorted(days, key=lambda d: d["date"])
    grid, weeks = _grid(days)
    total = sum(d["count"] for d in days)
    active = sum(1 for d in days if d["count"] > 0)
    streak = 0
    for d in reversed(days):
        if d["count"] <= 0:
            break
        streak += 1
    busiest = sorted((d for d in days if d["count"] > 0), key=lambda d: (-d["count"], d["date"]))[:3]

    W, H = 1200, 420
    margin_l, margin_r, margin_t = 72, 28, 124
    row_h, cell_h = 34, 18
    cell = (W - margin_l - margin_r) / max(1, weeks)
    cell_w = max(4.0, cell - 3.0)
    plot_h = 6 * row_h + cell_h
    span = max(0.0, (weeks - 1) * cell)

    parts = [
        f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
        f'<text x="36" y="36" font-family="{FONT}" font-size="13" letter-spacing="2.4" font-weight="600" fill="{t["line"]}">LAST 12 MONTHS</text>',
        f'<text x="36" y="60" font-family="{FONT}" font-size="15" fill="{t["muted"]}">'
        f'{escape(user)} · {active} days · current run {streak} day{"s" if streak != 1 else ""} · drawn {generated.isoformat()}</text>',
        f'<text x="{W - 36}" y="36" text-anchor="end" font-family="{FONT}" font-size="13" letter-spacing="2" fill="{t["muted"]}">COMMITS</text>',
        f'<text x="{W - 36}" y="64" text-anchor="end" font-family="{FONT}" font-size="28" font-weight="700" fill="{t["ink"]}">{total:,}</text>',
    ]

    if busiest:
        bits = []
        for d in busiest:
            when = iso_date(d["date"])
            bits.append(f'{when.day} {when.strftime("%b")} · {d["count"]}')
        parts.append(
            f'<text x="36" y="96" font-family="{FONT}" font-size="12" fill="{t["muted"]}">'
            f'Peak  {"   ".join(bits)}</text>'
        )

    last_month = None
    for w in range(weeks):
        day = iso_date(grid[w * 7]["date"])
        if day.month == last_month:
            continue
        last_month = day.month
        parts.append(
            f'<text x="{margin_l + w * cell:.1f}" y="{margin_t - 10}" font-family="{FONT}" font-size="11" fill="{t["muted"]}">{day.strftime("%b")}</text>'
        )

    snake = []
    for r in range(7):
        yy = margin_t + r * row_h
        parts.append(
            f'<text x="{margin_l - 10}" y="{yy + 13}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t["muted"]}">{WEEKDAYS[r]}</text>'
        )
        for w in range(weeks):
            rec = grid[w * 7 + r]
            x = margin_l + w * cell
            y = yy
            color = t["levels"][min(4, rec["level"])]
            pulse = ""
            if rec["level"] >= 4:
                pulse = '<animate attributeName="opacity" values="1;0.35;1" dur="1.3s" repeatCount="indefinite"/>'
            parts.append(
                f'<rect x="{x:.2f}" y="{y}" width="{cell_w:.2f}" height="{cell_h}" rx="3" fill="{color}">'
                f'<title>{rec["date"]}: {rec["count"]} contribution{"s" if rec["count"] != 1 else ""}</title>{pulse}</rect>'
            )
            if rec["date"] == generated.isoformat():
                parts.append(
                    f'<rect x="{x - 1.5:.2f}" y="{y - 1.5}" width="{cell_w + 3:.2f}" height="{cell_h + 3}" rx="4" fill="none" stroke="{t["ice"]}" stroke-width="1.6">'
                    f'<animate attributeName="stroke-opacity" values="1;0.15;1" dur="1.1s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            # Snake goes down a column, then up the next, so it leaves column 1 immediately.
            order = r if w % 2 == 0 else 6 - r
            snake.append((w, order, x + cell_w / 2, y + cell_h / 2))

    snake.sort()
    d = f'M {snake[0][2]:.1f},{snake[0][3]:.1f}'
    length = 0.0
    px, py = snake[0][2], snake[0][3]
    for _, _, x, y in snake[1:]:
        length += math.hypot(x - px, y - py)
        d += f' L {x:.1f},{y:.1f}'
        px, py = x, y
    trail = max(80.0, min(260.0, length * 0.045))

    parts.append(f'<path id="{theme}-walk" d="{d}" fill="none"/>')
    for begin, color in (("0s", t["scan"]), ("-12s", t["line"])):
        parts.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round" '
            f'stroke-dasharray="{trail:.1f} {max(1.0, length - trail):.1f}">'
            f'<animate attributeName="stroke-dashoffset" from="0" to="-{length:.1f}" dur="24s" begin="{begin}" repeatCount="indefinite"/>'
            f"</path>"
        )
    parts.append(
        f'<g>'
        f'<rect x="{margin_l - 18:.1f}" y="{margin_t - 6}" width="36" height="{plot_h + 12}" fill="{t["scan"]}" opacity="0.16"/>'
        f'<rect x="{margin_l:.1f}" y="{margin_t - 6}" width="3" height="{plot_h + 12}" fill="{t["ink"]}"/>'
        f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{span:.1f} 0" dur="11s" repeatCount="indefinite"/>'
        f'</g>'
    )
    for begin in ("0s", "-12s"):
        parts.append(
            f'<g>'
            f'<circle r="9" fill="{t["line"]}" opacity="0.45" filter="url(#{theme}-glow)"/>'
            f'<circle r="3.6" fill="{t["ink"]}"/>'
            f'<animateMotion dur="24s" begin="{begin}" repeatCount="indefinite" calcMode="linear">'
            f'<mpath href="#{theme}-walk" xlink:href="#{theme}-walk"/>'
            f'</animateMotion></g>'
        )

    parts.append(
        f'<text x="36" y="{H - 18}" font-family="{FONT}" font-size="12" fill="{t["muted"]}">'
        f'A light walks every day, down one week and up the next, then starts again.</text>'
    )
    kx = W - 36 - 5 * 16
    parts.append(f'<text x="{kx - 8}" y="{H - 18}" text-anchor="end" font-family="{FONT}" font-size="11" fill="{t["muted"]}">Less</text>')
    for i, c in enumerate(t["levels"]):
        parts.append(f'<rect x="{kx + i * 16}" y="{H - 30}" width="12" height="12" rx="2" fill="{c}"/>')
    parts.append(f'<text x="{kx + 5 * 16 + 2}" y="{H - 18}" font-family="{FONT}" font-size="11" fill="{t["muted"]}">More</text>')

    return (
        f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" role="img" '
        f'aria-label="A year of {escape(user)} GitHub contributions. A scanner crosses the full grid and a light walks every day.">'
        f'<defs><filter id="{theme}-glow"><feGaussianBlur stdDeviation="2.2"/></filter></defs>'
        + "".join(parts)
        + "</svg>\n"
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
        svg = build_year(days, theme, args.user, generated)
        path = out_dir / f"year-{theme}.svg"
        path.write_text(svg, encoding="utf-8")
        print(f"wrote {path} ({path.stat().st_size} bytes)")
    total = sum(d["count"] for d in days)
    ds = sorted(d["date"] for d in days)
    print(f"total contributions: {total}  days: {len(days)}  range: {ds[0]} → {ds[-1]}")


if __name__ == "__main__":
    raise SystemExit(main())
