#!/usr/bin/env python3
"""Generate original Line 22 map art for the ehjw22 profile README.

Produces light and dark SVG assets. No external fonts, no JS.
Animations are SMIL and are meant to run inside <img>.
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT = "-apple-system,'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------

STATIONS = [
    {"code": "22-1", "name": "Singapore Poly", "sub": "Apr 2025  ·  SPOT", "xy": (118, 412), "label": "below-right", "major": True, "id": "origin"},
    {"code": "22-2", "name": "Wellness App", "sub": "Node  ·  Express  ·  MySQL", "xy": (286, 318), "label": "above", "major": False, "id": "wellness"},
    {"code": "22-3", "name": "Restaurant", "sub": "PostgreSQL  ·  Prisma", "xy": (438, 368), "label": "below", "major": False, "id": "restaurant"},
    {"code": "22-4", "name": "Scream Fest", "sub": "Supabase  ·  Vercel", "xy": (602, 232), "label": "above", "major": True, "id": "scream-fest"},
    {"code": "22-5", "name": "Degree Pathways", "sub": "pandas  ·  UiPath", "xy": (772, 306), "label": "below", "major": False, "id": "pathways"},
    {"code": "22-6", "name": "Igniters", "sub": "OCBC Ignite  ·  Nov 2026", "xy": (868, 206), "label": "above", "major": True, "id": "igniters"},
    {"code": "22-7", "name": "Internship", "sub": "Mar 2027  ·  open", "xy": (1068, 158), "label": "below", "major": True, "terminus": True, "id": "internship"},
]

# Express rail (Line 8) — fewer stops, higher arc
LINE8 = [
    (118, 412),
    (170, 250),
    (300, 140),
    (450, 125),
    (602, 232),
    (740, 145),
    (868, 206),
    (1068, 158),
]

# Bus service 22B — a feeder that hugs the lower stops
BUS_22B = [
    (230, 500),
    (380, 508),
    (520, 500),
    (680, 508),
    (840, 492),
    (980, 455),
    (1120, 410),
]


def catmull_rom_to_bezier(points):
    pts = [points[0]] + list(points) + [points[-1]]
    d = [f"M {points[0][0]:.1f},{points[0][1]:.1f}"]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        c1x = p1[0] + (p2[0] - p0[0]) / 6
        c1y = p1[1] + (p2[1] - p0[1]) / 6
        c2x = p2[0] - (p3[0] - p1[0]) / 6
        c2y = p2[1] - (p3[1] - p1[1]) / 6
        d.append(f"C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(d)


THEMES = {
    "dark": {
        "bg0": "#14171D",
        "bg1": "#0C0E12",
        "water": "#121826",
        "ink": "#0C0E12",
        "panel": "#0C0E12",
        "panel_stroke": "#2A2E36",
        "cream": "#F3EDE0",
        "muted": "#A89F8D",
        "dot": "#ffffff",
        "dot_op": "0.045",
        "line22": "#F2B33D",
        "line22b": "#C4841A",
        "line22_hi": "#FFE09A",
        "line8": "#6EA0FF",
        "bus": "#E25B4A",
        "ants22": "#FFF6D8",
        "ok": "#3DDA8A",
        "vehicle_body": "#F3EDE0",
        "vehicle_ink": "#0C0E12",
        "window": "#14171D",
        "glow_op": "0.22",
        "water_stroke": "#1C2433",
    },
    "light": {
        "bg0": "#F3EFE6",
        "bg1": "#EDE6D6",
        "water": "#D4E2EF",
        "ink": "#1A1D23",
        "panel": "#FFFcf6",
        "panel_stroke": "#C9C1B0",
        "cream": "#1A1D23",
        "muted": "#5E584C",
        "dot": "#1A1D23",
        "dot_op": "0.06",
        "line22": "#D4890E",
        "line22b": "#A86A0A",
        "line22_hi": "#F2B33D",
        "line8": "#2F62D9",
        "bus": "#C83C2C",
        "ants22": "#7A4D08",
        "ok": "#1A8F55",
        "vehicle_body": "#1A1D23",
        "vehicle_ink": "#FFFcf6",
        "window": "#F3EFE6",
        "glow_op": "0.18",
        "water_stroke": "#B9CCDC",
    },
}


# ---------------------------------------------------------------------------
# Vehicles
# ---------------------------------------------------------------------------

def train_group(path_d, theme, begin, dur, name, reverse=False):
    t = THEMES[theme]
    kp = ' keyPoints="1;0" keyTimes="0;1" calcMode="linear"' if reverse else ""
    # A small metro car. rotate=auto keeps it tangent to the track.
    return f'''  <g aria-label="{escape(name)}">
    <g>
      <rect x="-17" y="-8" width="34" height="16" rx="4" fill="{t['vehicle_body']}" stroke="{t['vehicle_ink']}" stroke-width="1.2"/>
      <rect x="-11" y="-5" width="8" height="6" rx="1" fill="{t['window']}"/>
      <rect x="3" y="-5" width="8" height="6" rx="1" fill="{t['window']}"/>
      <circle cx="-11" cy="8.5" r="2.1" fill="{t['vehicle_ink']}"/>
      <circle cx="11" cy="8.5" r="2.1" fill="{t['vehicle_ink']}"/>
      <animateMotion dur="{dur}" begin="{begin}" repeatCount="indefinite" rotate="auto"{kp}>
        <mpath href="#{path_d}"/>
      </animateMotion>
    </g>
  </g>'''


def bus_group(path_id, theme, begin, dur, name, reverse=False):
    t = THEMES[theme]
    kp = ' keyPoints="1;0" keyTimes="0;1" calcMode="linear"' if reverse else ""
    # Distinct from the train: flatter, a roof bar, bigger wheels, a destination pip.
    return f'''  <g aria-label="{escape(name)}">
    <g>
      <rect x="-18" y="-9" width="36" height="15" rx="3" fill="{t['bus']}"/>
      <rect x="-18" y="-11" width="36" height="4" rx="1.5" fill="{t['vehicle_body']}" fill-opacity="0.85"/>
      <rect x="-12" y="-6" width="7" height="6" rx="0.8" fill="{t['window']}"/>
      <rect x="-2" y="-6" width="7" height="6" rx="0.8" fill="{t['window']}"/>
      <rect x="8" y="-6" width="6" height="6" rx="0.8" fill="{t['window']}"/>
      <circle cx="-10" cy="8" r="2.6" fill="{t['vehicle_ink']}"/>
      <circle cx="10" cy="8" r="2.6" fill="{t['vehicle_ink']}"/>
      <circle cx="-10" cy="8" r="1.1" fill="{t['muted']}"/>
      <circle cx="10" cy="8" r="1.1" fill="{t['muted']}"/>
      <animateMotion dur="{dur}" begin="{begin}" repeatCount="indefinite" rotate="auto"{kp}>
        <mpath href="#{path_id}"/>
      </animateMotion>
    </g>
  </g>'''


def station_nodes(theme):
    t = THEMES[theme]
    pts = [s["xy"] for s in STATIONS]
    line22 = catmull_rom_to_bezier(pts)
    line8 = catmull_rom_to_bezier(LINE8)
    bus = catmull_rom_to_bezier(BUS_22B)
    interchange = {"22-1", "22-4", "22-6", "22-7"}

    nodes = []
    for s in STATIONS:
        x, y = s["xy"]
        r = 8 if s.get("major") else 5.5
        sw = 2.6 if s.get("major") else 1.9
        fill = t["line22"] if s.get("terminus") else t["ink"]
        if s.get("terminus"):
            nodes.append(
                f'<circle cx="{x}" cy="{y}" r="{r+6}" fill="none" stroke="{t["line22"]}" stroke-width="1.4">'
                f'<animate attributeName="r" values="{r+6};{r+11};{r+6}" dur="2.4s" repeatCount="indefinite"/>'
                f'<animate attributeName="stroke-opacity" values="0.95;0.15;0.95" dur="2.4s" repeatCount="indefinite"/>'
                f"</circle>"
            )
        if s["code"] in interchange:
            nodes.append(
                f'<circle cx="{x}" cy="{y}" r="{r+4}" fill="none" stroke="{t["cream"]}" stroke-width="1.3" stroke-opacity="0.95"/>'
            )
        nodes.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{t["cream"]}" stroke-width="{sw}"/>'
        )

        name, sub, code, pos = escape(s["name"]), escape(s["sub"]), s["code"], s["label"]
        if pos == "above":
            tx, ty, anchor = x, y - 22, "middle"
        elif pos == "below":
            tx, ty, anchor = x, y + 22, "middle"
        elif pos == "below-right":
            tx, ty, anchor = x + 14, y + 22, "start"
        else:
            tx, ty, anchor = x, y - 22, "middle"
        if pos.startswith("below"):
            nodes.append(
                f'<text x="{tx}" y="{ty}" text-anchor="{anchor}" font-family="{FONT}" font-size="14" font-weight="700" fill="{t["cream"]}">{name}</text>'
            )
            nodes.append(
                f'<text x="{tx}" y="{ty+16}" text-anchor="{anchor}" font-family="{FONT}" font-size="11" fill="{t["muted"]}">{code}   {sub}</text>'
            )
        else:
            nodes.append(
                f'<text x="{tx}" y="{ty-16}" text-anchor="{anchor}" font-family="{FONT}" font-size="11" fill="{t["muted"]}">{code}   {sub}</text>'
            )
            nodes.append(
                f'<text x="{tx}" y="{ty}" text-anchor="{anchor}" font-family="{FONT}" font-size="14" font-weight="700" fill="{t["cream"]}">{name}</text>'
            )
    return line22, line8, bus, "".join(nodes)


def build_hero(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 580
    line22, line8, bus, nodes = station_nodes(theme)
    dots = []
    for x in range(40, 1200, 28):
        for y in range(40, 560, 28):
            dots.append(f'<circle cx="{x}" cy="{y}" r="0.7" fill="{t["dot"]}" fill-opacity="{t["dot_op"]}"/>')
    water = "M 640,580 C 700,520 760,540 820,490 C 900,420 980,475 1200,420 L 1200,580 Z"

    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-label="Transit map of Huang Jia Wei's path. Line 22, Line 8 and bus service 22B, with trains and buses moving between stations toward an internship in March 2027.">
  <defs>
    <linearGradient id="{theme}-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{t['bg0']}"/>
      <stop offset="1" stop-color="{t['bg1']}"/>
    </linearGradient>
    <linearGradient id="{theme}-g22" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t['line22b']}"/>
      <stop offset="0.55" stop-color="{t['line22']}"/>
      <stop offset="1" stop-color="{t['line22_hi']}"/>
    </linearGradient>
    <filter id="{theme}-soft"><feGaussianBlur stdDeviation="3.5"/></filter>
  </defs>
  <rect width="{W}" height="{H}" fill="url(#{theme}-bg)"/>
  <path d="{water}" fill="{t['water']}"/>
  <g>{''.join(dots)}</g>
  <path d="M 820,490 C 900,420 980,475 1180,430" fill="none" stroke="{t['water_stroke']}" stroke-width="18"/>

  <!-- Line 8 (express) under Line 22 -->
  <path d="{line8}" fill="none" stroke="{t['line8']}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" opacity="0.16" filter="url(#{theme}-soft)"/>
  <path d="{line8}" fill="none" stroke="{t['line8']}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Bus 22B -->
  <path d="{bus}" fill="none" stroke="{t['bus']}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0.95"/>
  <path d="{bus}" fill="none" stroke="{t['bus']}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="2 8" stroke-opacity="0.95">
    <animate attributeName="stroke-dashoffset" from="0" to="-10" dur="0.7s" repeatCount="indefinite"/>
  </path>

  <!-- Line 22 -->
  <path d="{line22}" fill="none" stroke="{t['line22']}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" opacity="{t['glow_op']}" filter="url(#{theme}-soft)"/>
  <path d="{line22}" fill="none" stroke="url(#{theme}-g22)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{line22}" fill="none" stroke="{t['ants22']}" stroke-width="2" stroke-linecap="round" stroke-dasharray="6 16" stroke-opacity="0.45">
    <animate attributeName="stroke-dashoffset" from="0" to="-22" dur="1.1s" repeatCount="indefinite"/>
  </path>

  <!-- Motion paths (invisible, referenced by vehicles) -->
  <path id="{theme}-path-22" d="{line22}" fill="none"/>
  <path id="{theme}-path-8" d="{line8}" fill="none"/>
  <path id="{theme}-path-bus" d="{bus}" fill="none"/>

  <!-- Title cartouche -->
  <g font-family="{FONT}">
    <rect x="36" y="24" width="312" height="118" rx="6" fill="{t['panel']}" stroke="{t['panel_stroke']}"/>
    <rect x="36" y="24" width="8" height="118" fill="{t['line22']}"/>
    <text x="60" y="54" font-size="11" letter-spacing="3.5" fill="{t['line22']}" font-weight="600">LINE 22  ·  THE EVAN LINE</text>
    <text x="60" y="88" font-size="28" font-weight="700" fill="{t['cream']}">Huang Jia Wei</text>
    <text x="60" y="114" font-size="13" fill="{t['muted']}">IT (AI &amp; Analytics)  ·  Singapore Polytechnic</text>
  </g>

  <!-- Next departure plaque -->
  <g font-family="{FONT}" transform="translate(860, 24)">
    <rect x="0" y="0" width="304" height="72" rx="6" fill="{t['panel']}" stroke="{t['panel_stroke']}"/>
    <circle cx="28" cy="36" r="6" fill="{t['ok']}">
      <animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/>
    </circle>
    <text x="48" y="30" font-size="10" letter-spacing="2" fill="{t['muted']}" font-weight="600">NEXT DEPARTURE</text>
    <text x="48" y="52" font-size="15" font-weight="600" fill="{t['cream']}">Internship  ·  March 2027</text>
  </g>

  <!-- Legend -->
  <g font-family="{FONT}" transform="translate(36, 456)">
    <text x="0" y="0" font-size="10" letter-spacing="2" fill="{t['muted']}" font-weight="600">LEGEND</text>
    <line x1="0" y1="20" x2="34" y2="20" stroke="{t['line22']}" stroke-width="5" stroke-linecap="round"/>
    <text x="44" y="24" font-size="12" fill="{t['cream']}">Line 22 — local</text>
    <line x1="0" y1="40" x2="34" y2="40" stroke="{t['line8']}" stroke-width="5" stroke-linecap="round"/>
    <text x="44" y="44" font-size="12" fill="{t['cream']}">Line 8 — express</text>
    <line x1="0" y1="60" x2="34" y2="60" stroke="{t['bus']}" stroke-width="5" stroke-linecap="round"/>
    <text x="44" y="64" font-size="12" fill="{t['cream']}">Service 22B — bus</text>
    <circle cx="17" cy="86" r="6.5" fill="none" stroke="{t['cream']}" stroke-width="1.6"/>
    <circle cx="17" cy="86" r="3.4" fill="{t['ink']}" stroke="{t['cream']}" stroke-width="1.3"/>
    <text x="44" y="90" font-size="12" fill="{t['cream']}">Interchange</text>
  </g>

  {nodes}

  {train_group(theme + "-path-22", theme, "0s", "10s", "Train 22-A")}
  {train_group(theme + "-path-22", theme, "0s", "10s", "Train 22-B", reverse=True)}
  {train_group(theme + "-path-8", theme, "1.2s", "12s", "Train 8-A")}
  {bus_group(theme + "-path-bus", theme, "0.4s", "11s", "Bus 22B-1")}
  {bus_group(theme + "-path-bus", theme, "0.4s", "11s", "Bus 22B-2", reverse=True)}
</svg>
'''


# ---------------------------------------------------------------------------
# Arriving sign, transfers, tickets, departure board
# ---------------------------------------------------------------------------

def build_arriving(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 88
    # Chevrons march along a bottom band, clear of the title
    chevs = []
    for i in range(28):
        x = 24 + i * 18
        chevs.append(
            f'<path d="M {x} 76 L {x+8} 72 L {x} 68" fill="none" stroke="{t["line22"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity="0.2">'
            f'<animate attributeName="opacity" values="0.15;1;0.15" dur="1.6s" begin="{i*0.06:.2f}s" repeatCount="indefinite"/>'
            f"</path>"
        )
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Platform sign: now arriving, Internship, March 2027.">
  <rect width="{W}" height="{H}" fill="{t['bg1']}"/>
  <rect x="8" y="8" width="{W-16}" height="{H-16}" rx="6" fill="{t['panel']}" stroke="{t['panel_stroke']}"/>
  <rect x="8" y="8" width="8" height="{H-16}" fill="{t['line22']}"/>
  <circle cx="44" cy="44" r="7" fill="{t['ok']}">
    <animate attributeName="opacity" values="1;0.2;1" dur="1.2s" repeatCount="indefinite"/>
  </circle>
  <text x="64" y="36" font-family="{FONT}" font-size="11" letter-spacing="3" font-weight="700" fill="{t['line22']}">NOW ARRIVING</text>
  <text x="64" y="62" font-family="{FONT}" font-size="20" font-weight="700" fill="{t['cream']}">Internship  ·  March 2027</text>
  <text x="1160" y="38" text-anchor="end" font-family="{FONT}" font-size="11" letter-spacing="2" fill="{t['muted']}">PLATFORM  22-7</text>
  <g>{''.join(chevs)}</g>
</svg>
'''


def build_transfers(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 186
    lines = [
        ("Python", t["line22"], "analysis, scripts, the degree-pathway work"),
        ("JavaScript", t["line8"], "Scream Fest, Wellness, Restaurant"),
        ("SQL  ·  Postgres  ·  MySQL", t["ok"], "schemas, Prisma, row-level security"),
        ("Node.js  ·  Express", t["bus"], "APIs, JWT, session auth"),
        ("Supabase  ·  Vercel  ·  Git", "#9B7AE0" if theme == "dark" else "#6B4CBF", "deploy, data, versioning"),
        ("pandas  ·  NumPy  ·  Matplotlib  ·  scikit-learn  ·  UiPath", t["cream"], "the analytics toolkit"),
    ]
    rows, y = [], 48
    for name, color, desc in lines:
        rows.append(
            f'<line x1="36" y1="{y}" x2="88" y2="{y}" stroke="{color}" stroke-width="6" stroke-linecap="round"/>'
            f'<text x="106" y="{y+5}" font-family="{FONT}" font-size="15" font-weight="700" fill="{t["cream"]}">{escape(name)}</text>'
            f'<text x="700" y="{y+5}" font-family="{FONT}" font-size="13" fill="{t["muted"]}">{escape(desc)}</text>'
        )
        y += 22
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Transfer lines listing languages and tools.">
  <rect width="{W}" height="{H}" fill="{t['bg1']}"/>
  <text x="36" y="24" font-family="{FONT}" font-size="10" letter-spacing="2.5" fill="{t['muted']}" font-weight="600">TRANSFERS</text>
  {''.join(rows)}
</svg>
'''


TICKETS = [
    ("origin", "22-1", "Singapore Poly", "Origin  ·  Apr 2025"),
    ("wellness", "22-2", "Wellness App", "Node  ·  Express"),
    ("restaurant", "22-3", "Restaurant", "PostgreSQL  ·  Prisma"),
    ("scream-fest", "22-4", "Scream Fest", "Code  ·  live site"),
    ("pathways", "22-5", "Degree Pathways", "pandas  ·  UiPath"),
    ("igniters", "22-6", "Igniters", "Live demo  ·  Nov 2026"),
    ("internship", "22-7", "Internship", "from Mar 2027"),
]


def build_ticket(theme: str, code: str, name: str, sub: str) -> str:
    t = THEMES[theme]
    W, H = 164, 72
    stripe = t["line22"]
    if code == "22-7":
        stripe = t["ok"]
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(code)} {escape(name)}">
  <rect width="{W}" height="{H}" rx="8" fill="{t['panel']}" stroke="{t['panel_stroke']}"/>
  <rect width="7" height="{H}" rx="0" fill="{stripe}"/>
  <text x="16" y="22" font-family="{FONT}" font-size="10" letter-spacing="1.5" font-weight="700" fill="{t['muted']}">{escape(code)}</text>
  <text x="16" y="42" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{t['cream']}">{escape(name)}</text>
  <text x="16" y="59" font-family="{FONT}" font-size="10" fill="{t['muted']}">{escape(sub)}</text>
</svg>
'''


def build_board(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 340
    rows = [
        ("22-1", "Singapore Poly", "Origin", "Apr 2025  ·  SPOT", False),
        ("22-2", "Wellness App", "Arrived", "Node  ·  Express  ·  MySQL  ·  JWT", False),
        ("22-3", "Restaurant Ordering", "Arrived", "PostgreSQL  ·  Prisma", False),
        ("22-4", "SP Scream Fest", "On platform", "24 Oct 2026  ·  live", False),
        ("22-5", "Degree Pathways", "Arrived", "pandas  ·  UiPath", False),
        ("22-6", "Igniters", "Arrived", "OCBC Ignite  ·  21 Nov 2026", False),
        ("22-7", "Internship", "Next", "March 2027  ·  standing by", True),
    ]
    body = []
    y = 92
    # header
    body.append(f'<text x="36" y="32" font-family="{FONT}" font-size="11" letter-spacing="2.5" font-weight="700" fill="{t["line22"]}">LINE 22  ·  DEPARTURES</text>')
    body.append(f'<text x="1164" y="32" text-anchor="end" font-family="{FONT}" font-size="11" letter-spacing="1.5" fill="{t["muted"]}">SINGAPORE</text>')
    body.append(f'<text x="36" y="64" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{t["muted"]}">CODE</text>')
    body.append(f'<text x="130" y="64" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{t["muted"]}">DESTINATION</text>')
    body.append(f'<text x="520" y="64" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{t["muted"]}">STATUS</text>')
    body.append(f'<text x="720" y="64" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{t["muted"]}">NOTES</text>')
    body.append(f'<line x1="36" y1="74" x2="1164" y2="74" stroke="{t["panel_stroke"]}" stroke-width="1"/>')
    for code, dest, status, notes, nxt in rows:
        fill = t["line22"] if nxt else t["cream"]
        stfill = t["ok"] if nxt else t["muted"]
        if nxt:
            body.append(f'<rect x="28" y="{y-20}" width="1144" height="32" rx="4" fill="{t["line22"]}" fill-opacity="0.10"/>')
        body.append(f'<text x="36" y="{y}" font-family="{MONO}" font-size="15" font-weight="700" fill="{fill}">{code}</text>')
        body.append(f'<text x="130" y="{y}" font-family="{FONT}" font-size="15" font-weight="700" fill="{fill}">{escape(dest)}</text>')
        body.append(f'<text x="520" y="{y}" font-family="{MONO}" font-size="14" fill="{stfill}">{escape(status)}</text>')
        body.append(f'<text x="720" y="{y}" font-family="{FONT}" font-size="14" fill="{t["muted"]}">{escape(notes)}</text>')
        if nxt:
            body.append(
                f'<circle cx="500" cy="{y-4}" r="4" fill="{t["ok"]}">'
                f'<animate attributeName="opacity" values="1;0.2;1" dur="1.2s" repeatCount="indefinite"/>'
                f"</circle>"
            )
        y += 34
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Departure board for Line 22 projects, with Internship in March 2027 as the next departure.">
  <rect width="{W}" height="{H}" fill="{t['bg1']}"/>
  {''.join(body)}
</svg>
'''


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    written = []
    for theme in ("dark", "light"):
        mapping = {
            f"hero-{theme}.svg": build_hero(theme),
            f"arriving-{theme}.svg": build_arriving(theme),
            f"transfers-{theme}.svg": build_transfers(theme),
            f"board-{theme}.svg": build_board(theme),
        }
        for name, svg in mapping.items():
            path = ASSETS / name
            path.write_text(svg)
            written.append(path)
        for key, code, name, sub in TICKETS:
            path = ASSETS / f"ticket-{key}-{theme}.svg"
            path.write_text(build_ticket(theme, code, name, sub))
            written.append(path)
    for p in written:
        print(f"{p.relative_to(ROOT)}  {p.stat().st_size} bytes")


if __name__ == "__main__":
    main()
