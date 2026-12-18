#!/usr/bin/env python3
"""Draw the profile hero and the stack strip. Standard library only.

The hero is a field of light that crosses the full width, with three orbits
on the right. Nothing here is the contribution calendar — that is
generate_contributions.py.
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT = "-apple-system,'Segoe UI','Helvetica Neue',Arial,sans-serif"

THEMES = {
    "dark": {
        "bg": "#090b10",
        "bg2": "#121722",
        "ink": "#f4f1ea",
        "muted": "#9aa3b5",
        "line": "#ffb703",
        "ice": "#7dd3fc",
        "dim": "#1a2230",
        "panel": "#10141c",
    },
    "light": {
        "bg": "#f6f1e7",
        "bg2": "#fffaf3",
        "ink": "#141820",
        "muted": "#5e6675",
        "line": "#c47d00",
        "ice": "#1d6a96",
        "dim": "#e7dfd0",
        "panel": "#fffaf3",
    },
}

SKILLS = [
    "Python",
    "JavaScript",
    "Node.js",
    "Express",
    "SQL",
    "PostgreSQL",
    "MySQL",
    "Prisma",
    "Supabase",
    "Vercel",
    "Git",
    "pandas",
    "NumPy",
    "Matplotlib",
    "scikit-learn",
    "UiPath",
]


def orbit(cx, cy, rx, ry) -> str:
    return (
        f"M {cx - rx},{cy} "
        f"A {rx},{ry} 0 1 1 {cx + rx},{cy} "
        f"A {rx},{ry} 0 1 1 {cx - rx},{cy}"
    )


def build_hero(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 520
    cx, cy = 900, 268
    beams = []
    for i, y in enumerate(range(36, 500, 36)):
        color = t["line"] if i % 2 == 0 else t["ice"]
        beams.append(
            f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{color}" stroke-width="1.25" '
            f'stroke-dasharray="70 1130" stroke-opacity="0.55">'
            f'<animate attributeName="stroke-dashoffset" from="0" to="-1200" dur="{7 + (i % 4)}s" '
            f'begin="-{i * 0.45:.2f}s" repeatCount="indefinite"/>'
            f"</line>"
        )
    orbits = [
        (210, 86, t["ice"], "16s", "0s"),
        (150, 118, t["line"], "11s", "-3s"),
        (78, 78, t["ink"], "7s", "-1.5s"),
    ]
    rings = []
    for i, (rx, ry, color, dur, begin) in enumerate(orbits):
        rings.append(
            f'<path id="{theme}-orbit-{i}" d="{orbit(cx, cy, rx, ry)}" fill="none" '
            f'stroke="{color}" stroke-width="1.25" stroke-opacity="0.55"/>'
        )
        rings.append(
            f'<circle r="5" fill="{color}">'
            f'<animateMotion dur="{dur}" begin="{begin}" repeatCount="indefinite">'
            f'<mpath href="#{theme}-orbit-{i}"/>'
            f"</animateMotion></circle>"
        )
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Evan Huang. Diploma in IT, AI and Analytics, Singapore Polytechnic. Looking for a software engineering internship from March 2027.">
  <defs>
    <linearGradient id="{theme}-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['bg']}"/>
      <stop offset="1" stop-color="{t['bg2']}"/>
    </linearGradient>
    <linearGradient id="{theme}-fade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t['bg']}"/>
      <stop offset="0.72" stop-color="{t['bg']}" stop-opacity="0.92"/>
      <stop offset="1" stop-color="{t['bg']}" stop-opacity="0"/>
    </linearGradient>
    <filter id="{theme}-glow"><feGaussianBlur stdDeviation="18"/></filter>
  </defs>
  <rect width="{W}" height="{H}" fill="url(#{theme}-bg)"/>
  <circle cx="{cx}" cy="{cy}" r="150" fill="{t['line']}" opacity="0.14" filter="url(#{theme}-glow)">
    <animate attributeName="opacity" values="0.08;0.2;0.08" dur="7s" repeatCount="indefinite"/>
  </circle>
  <g>{''.join(beams)}</g>
  <g>{''.join(rings)}</g>
  <rect width="640" height="{H}" fill="url(#{theme}-fade)"/>
  <g font-family="{FONT}">
    <text x="56" y="78" font-size="13" letter-spacing="3.2" font-weight="700" fill="{t['line']}">SINGAPORE POLYTECHNIC  ·  SPOT</text>
    <text x="56" y="168" font-size="68" font-weight="700" fill="{t['ink']}">Evan Huang</text>
    <text x="56" y="214" font-size="22" fill="{t['muted']}">Diploma in IT, AI &amp; Analytics</text>
    <text x="56" y="248" font-size="16" fill="{t['muted']}">Year 2  ·  April 2025 – April 2028</text>
    <line x1="56" y1="286" x2="280" y2="286" stroke="{t['line']}" stroke-width="2"/>
    <text x="56" y="332" font-size="20" font-weight="700" fill="{t['ink']}">Software engineering internship</text>
    <text x="56" y="364" font-size="18" fill="{t['line']}">from March 2027</text>
  </g>
  <g font-family="{FONT}" text-anchor="middle">
    <text x="{cx}" y="{cy - 6}" font-size="13" letter-spacing="3" fill="{t['muted']}">NEXT</text>
    <text x="{cx}" y="{cy + 24}" font-size="28" font-weight="700" fill="{t['ink']}">2027</text>
  </g>
</svg>
'''


def build_stack(theme: str) -> str:
    t = THEMES[theme]
    rows: list[list[tuple[str, float]]] = []
    row: list[tuple[str, float]] = []
    used = 36.0
    max_w = 1164.0
    for name in SKILLS:
        w = 28 + len(name) * 8.2
        if row and used + w > max_w:
            rows.append(row)
            row = []
            used = 36.0
        row.append((name, w))
        used += w + 10
    if row:
        rows.append(row)

    body = []
    y = 8
    for line in rows:
        x = 36.0
        for name, w in line:
            body.append(
                f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="36" rx="18" fill="{t["panel"]}" stroke="{t["dim"]}"/>'
                f'<rect x="{x + 12:.1f}" y="{y + 14}" width="8" height="8" rx="4" fill="{t["line"]}"/>'
                f'<text x="{x + 28:.1f}" y="{y + 24}" font-family="{FONT}" font-size="14" font-weight="600" fill="{t["ink"]}">{escape(name)}</text>'
            )
            x += w + 10
        y += 48
    height = y + 4
    return (
        f'<svg width="1200" height="{height}" viewBox="0 0 1200 {height}" xmlns="http://www.w3.org/2000/svg" role="img" '
        f'aria-label="Skills: {escape(", ".join(SKILLS))}.">'
        f'<rect width="1200" height="{height}" fill="{t["bg"]}"/>'
        + "".join(body)
        + "</svg>\n"
    )


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        for name, svg in (
            (f"hero-{theme}.svg", build_hero(theme)),
            (f"stack-{theme}.svg", build_stack(theme)),
        ):
            path = ASSETS / name
            path.write_text(svg, encoding="utf-8")
            print(f"{path.relative_to(ROOT)}  {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
