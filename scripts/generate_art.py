#!/usr/bin/env python3
"""Cyberpunk hero and stack board for the profile README.

Stack tiles use the real Simple Icons marks (CC0). Matplotlib is the Devicon
mark (MIT), because Simple Icons does not ship one. No network at build time.
"""
from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ICONS = ASSETS / "icons"
FONT = "-apple-system,'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

THEMES = {
    "dark": {
        "bg": "#05040c",
        "bg2": "#12081f",
        "ink": "#e9fbff",
        "muted": "#93a0bd",
        "cyan": "#00f0ff",
        "magenta": "#ff2bd6",
        "yellow": "#f6f25a",
        "grid": "#1a2744",
        "panel": "#0c0a16",
        "plate": "#f4f6f8",
    },
    "light": {
        "bg": "#f4f7fb",
        "bg2": "#e7eefc",
        "ink": "#10131c",
        "muted": "#445066",
        "cyan": "#007c8c",
        "magenta": "#c40078",
        "yellow": "#8a6400",
        "grid": "#c9d4ea",
        "panel": "#ffffff",
        "plate": "#f4f6f8",
    },
}

# slug, label, brand hex. Matplotlib keeps the colors baked into its file.
STACK = [
    ("python", "Python", "3776AB"),
    ("javascript", "JavaScript", "F7DF1E"),
    ("nodedotjs", "Node.js", "5FA04E"),
    ("express", "Express", "000000"),
    ("postgresql", "PostgreSQL", "4169E1"),
    ("mysql", "MySQL", "4479A1"),
    ("prisma", "Prisma", "2D3748"),
    ("supabase", "Supabase", "3FCF8E"),
    ("vercel", "Vercel", "000000"),
    ("git", "Git", "F05032"),
    ("pandas", "pandas", "150458"),
    ("numpy", "NumPy", "013243"),
    ("matplotlib", "Matplotlib", ""),
    ("scikitlearn", "scikit-learn", "F7931E"),
    ("uipath", "UiPath", "FA4616"),
]


def _paths(slug: str) -> list[str]:
    raw = (ICONS / f"{slug}.svg").read_text(encoding="utf-8")
    found = re.findall(r"<path\b[^>]*\sd=\"([^\"]+)\"", raw)
    if not found:
        raise RuntimeError(f"No path in {slug}.svg")
    return found


def _matplotlib_markup(x: float, y: float, size: float) -> str:
    raw = (ICONS / "matplotlib.svg").read_text(encoding="utf-8")
    inner = re.sub(r"^<svg[^>]*>", "", raw.strip())
    inner = re.sub(r"</svg>\s*$", "", inner)
    scale = size / 128
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({scale:.5f})">{inner}</g>'


def _logo(slug: str, fill: str, x: float, y: float, size: float) -> str:
    if slug == "matplotlib":
        return _matplotlib_markup(x, y, size)
    scale = size / 24
    body = "".join(f'<path d="{d}" fill="#{fill}"/>' for d in _paths(slug))
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({scale:.4f})">{body}</g>'


def build_hero(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 680
    cx, cy, radius = 900, 268, 168
    grid = []
    for x in range(0, W + 1, 40):
        grid.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{t["grid"]}" stroke-width="1"/>')
    for y in range(0, H + 1, 40):
        grid.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{t["grid"]}" stroke-width="1"/>')
    floor = []
    for x in range(0, W + 1, 48):
        floor.append(
            f'<line x1="640" y1="500" x2="{x}" y2="{H}" stroke="{t["cyan"]}" stroke-opacity="0.28" stroke-width="1"/>'
        )
    skyline = []
    heights = [46, 78, 54, 110, 70, 132, 88, 60, 148, 96, 72, 120, 64, 100, 52, 84]
    sx = 48
    for i, h in enumerate(heights):
        color = t["magenta"] if i % 2 == 0 else t["cyan"]
        skyline.append(
            f'<rect x="{sx}" y="{560 - h}" width="36" height="{h}" fill="{color}" fill-opacity="0.16" '
            f'stroke="{color}" stroke-width="1.2"/>'
        )
        if i % 3 == 0:
            skyline.append(
                f'<rect x="{sx + 8}" y="{560 - h + 10}" width="8" height="6" fill="{t["yellow"]}">'
                f'<animate attributeName="opacity" values="0.15;1;0.15;1;0.2" dur="{0.7 + (i % 5) * 0.25:.2f}s" repeatCount="indefinite"/>'
                f"</rect>"
            )
        sx += 70
    rings = []
    for r in (radius, 112, 58):
        rings.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["cyan"]}" stroke-opacity="0.45" stroke-width="1.2"/>'
        )
    blips = [(-40, -70), (80, -30), (20, 90), (-90, 40), (55, 20)]
    for i, (dx, dy) in enumerate(blips):
        rings.append(
            f'<circle cx="{cx + dx}" cy="{cy + dy}" r="3.2" fill="{t["magenta"]}">'
            f'<animate attributeName="opacity" values="1;0.15;1" dur="{1.4 + i * 0.25:.2f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )
    brackets = [
        (28, 28, 1, 1),
        (W - 28, 28, -1, 1),
        (28, H - 28, 1, -1),
        (W - 28, H - 28, -1, -1),
    ]
    corners = []
    for x, y, sxn, syn in brackets:
        corners.append(
            f'<path d="M {x + sxn * 28},{y} H {x} V {y + syn * 28}" fill="none" stroke="{t["cyan"]}" stroke-width="2"/>'
        )
    ticker = "FULL STACK  //  DATA  //  LLMS  //  PYTHON  //  NODE  //  INTERNSHIP FROM MARCH 2027  //  "
    rain_chars = "01ABCDEFXYZ#$アイウエオカキク"
    rain = []
    for i, x in enumerate((18, 1096, 1124, 1152)):
        col = "".join(f'<tspan x="{x}" dy="15">{rain_chars[(i * 3 + n) % len(rain_chars)]}</tspan>' for n in range(28))
        rain.append(
            f'<text font-family="{MONO}" font-size="12" fill="{t["cyan"]}" opacity="0.45">{col}'
            f'<animateTransform attributeName="transform" type="translate" from="0 -180" to="0 220" '
            f'dur="{5 + i}s" repeatCount="indefinite"/>'
            f"</text>"
        )
    bars = []
    for i in range(7):
        dur = 0.55 + (i % 4) * 0.12
        bars.append(
            f'<rect x="{598 + i * 16}" width="8" fill="{t["cyan"] if i % 2 == 0 else t["magenta"]}">'
            f'<animate attributeName="y" values="400;352;388;360;400" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="height" values="12;60;24;52;12" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f"</rect>"
        )
    phrases = (
        "full-stack  /  data  /  LLMs",
        "SPOT  /  Singapore Polytechnic",
        "internship from March 2027",
    )
    typing = []
    for i, phrase in enumerate(phrases):
        typing.append(
            f'<clipPath id="{theme}-type-{i}">'
            f'<rect x="84" y="352" height="28" width="0">'
            f'<animate attributeName="width" values="0;430;430;0" keyTimes="0;0.18;0.30;0.33" '
            f'dur="13.5s" begin="{i * 4.5}s" repeatCount="indefinite"/>'
            f"</rect></clipPath>"
        )
        typing.append(
            f'<text x="84" y="372" clip-path="url(#{theme}-type-{i})" font-family="{MONO}" font-size="15" fill="{t["cyan"]}" opacity="0">'
            f'{escape(phrase)}'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.02;0.30;0.33" '
            f'dur="13.5s" begin="{i * 4.5}s" repeatCount="indefinite"/>'
            f"</text>"
        )
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Evan Huang. Diploma in IT, AI and Analytics, Singapore Polytechnic. Software engineering internship from March 2027.">
  <defs>
    <linearGradient id="{theme}-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['bg']}"/>
      <stop offset="1" stop-color="{t['bg2']}"/>
    </linearGradient>
    <linearGradient id="{theme}-fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{t['bg']}" stop-opacity="0"/>
      <stop offset="1" stop-color="{t['bg']}"/>
    </linearGradient>
    <filter id="{theme}-glow"><feGaussianBlur stdDeviation="8"/></filter>
    <clipPath id="{theme}-tick"><rect x="36" y="632" width="1128" height="32"/></clipPath>
    {''.join(p for p in typing if p.startswith("<clipPath"))}
  </defs>
  <rect width="{W}" height="{H}" fill="url(#{theme}-bg)"/>
  <g opacity="0.35">{''.join(rain)}</g>
  <g opacity="0.55">{''.join(grid)}</g>
  <g>{''.join(floor)}</g>
  <rect x="0" y="0" width="{W}" height="16" fill="{t['cyan']}" opacity="0.18">
    <animate attributeName="y" from="0" to="{H}" dur="4.6s" repeatCount="indefinite"/>
  </rect>
  <rect x="0" y="0" width="{W}" height="8" fill="{t['magenta']}" opacity="0.16">
    <animate attributeName="y" from="{H}" to="0" dur="7.2s" repeatCount="indefinite"/>
  </rect>
  <g>{''.join(skyline)}</g>
  <rect x="0" y="520" width="{W}" height="160" fill="url(#{theme}-fade)"/>
  <g>{''.join(rings)}</g>
  <circle cx="{cx}" cy="{cy}" r="24" fill="none" stroke="{t['cyan']}" stroke-width="1.4">
    <animate attributeName="r" values="24;{radius + 16}" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.7;0" dur="3.2s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{cx}" cy="{cy}" r="24" fill="none" stroke="{t['magenta']}" stroke-width="1.4">
    <animate attributeName="r" values="24;{radius + 16}" dur="3.2s" begin="-1.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.65;0" dur="3.2s" begin="-1.6s" repeatCount="indefinite"/>
  </circle>
  <g>
    <circle cx="{cx}" cy="{cy}" r="140" fill="none" stroke="{t['magenta']}" stroke-width="1.2" stroke-dasharray="3 9" stroke-opacity="0.8">
      <animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="16s" repeatCount="indefinite"/>
    </circle>
  </g>
  <g opacity="0.9">
    <path d="M {cx},{cy} L {cx},{cy - radius} A {radius},{radius} 0 0 1 {cx + radius},{cy} Z" fill="{t['cyan']}" opacity="0.22">
      <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="6s" repeatCount="indefinite"/>
    </path>
  </g>
  <circle cx="{cx}" cy="{cy}" r="4" fill="{t['yellow']}"/>
  <g font-family="{MONO}" text-anchor="middle" fill="{t['cyan']}">
    <text x="{cx}" y="{cy - 8}" font-size="11" letter-spacing="2">TARGET</text>
    <text x="{cx}" y="{cy + 16}" font-size="18" font-weight="700" fill="{t['ink']}">2027</text>
  </g>
  {''.join(corners)}
  <g font-family="{MONO}">
    <text x="56" y="58" font-size="13" letter-spacing="2.4" fill="{t['cyan']}">SP // SINGAPORE POLYTECHNIC // SPOT</text>
    <circle cx="1048" cy="52" r="5" fill="{t['yellow']}">
      <animate attributeName="opacity" values="1;0.2;1" dur="1.3s" repeatCount="indefinite"/>
    </circle>
    <text x="1062" y="57" font-size="13" letter-spacing="1.6" fill="{t['yellow']}">LIVE</text>
  </g>
  <g font-family="{FONT}" font-weight="700">
    <text x="58" y="168" font-size="74" fill="{t['magenta']}" opacity="0.9">EVAN HUANG
      <animate attributeName="opacity" values="0.9;0.15;0.9;0.9" dur="2.8s" repeatCount="indefinite"/>
    </text>
    <text x="64" y="168" font-size="74" fill="{t['cyan']}" opacity="0.75">EVAN HUANG</text>
    <text x="60" y="164" font-size="74" fill="{t['ink']}">EVAN HUANG</text>
  </g>
  <g font-family="{FONT}">
    <text x="60" y="214" font-size="22" fill="{t['muted']}">Diploma in IT, AI and Analytics</text>
    <text x="60" y="250" font-size="16" font-family="{MONO}" fill="{t['cyan']}">YEAR 2  /  SPOT  /  APR 2025 TO APR 2028</text>
  </g>
  <g>
    <rect x="60" y="278" width="520" height="118" fill="{t['panel']}" fill-opacity="0.88" stroke="{t['magenta']}" stroke-width="1.4"/>
    <rect x="60" y="278" width="6" height="118" fill="{t['magenta']}"/>
    <text x="84" y="312" font-family="{MONO}" font-size="12" letter-spacing="2.2" fill="{t['magenta']}">OPEN CHANNEL</text>
    <text x="84" y="344" font-family="{FONT}" font-size="20" font-weight="700" fill="{t['ink']}">Software engineering internship</text>
    {''.join(p for p in typing if p.startswith("<text"))}
  </g>
  <g>{''.join(bars)}</g>
  <g clip-path="url(#{theme}-tick)" font-family="{MONO}" font-size="14" letter-spacing="2.2" fill="{t['cyan']}">
    <g>
      <text x="0" y="654">{ticker}</text>
      <text x="1680" y="654">{ticker}</text>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-1680 0" dur="18s" repeatCount="indefinite"/>
    </g>
  </g>
  <rect x="18" y="18" width="{W - 36}" height="{H - 36}" fill="none" stroke="{t['cyan']}" stroke-opacity="0.35"/>
</svg>
'''


def build_stack(theme: str) -> str:
    t = THEMES[theme]
    cols = 5
    card_w, card_h = 208, 150
    gap_x, gap_y = 18, 16
    origin_x, origin_y = 42, 28
    logo = 64
    width = 1200
    rows = (len(STACK) + cols - 1) // cols
    height = origin_y + rows * card_h + (rows - 1) * gap_y + 28
    parts = [
        f'<rect width="{width}" height="{height}" fill="{t["bg"]}"/>',
        f'<rect x="16" y="12" width="{width - 32}" height="{height - 24}" fill="none" stroke="{t["cyan"]}" stroke-opacity="0.55" stroke-dasharray="8 6">'
        f'<animate attributeName="stroke-dashoffset" from="0" to="-140" dur="8s" repeatCount="indefinite"/>'
        f"</rect>",
    ]
    for i, (slug, label, fill) in enumerate(STACK):
        col, row = i % cols, i // cols
        x = origin_x + col * (card_w + gap_x)
        y = origin_y + row * (card_h + gap_y)
        stroke = t["cyan"] if i % 2 == 0 else t["magenta"]
        plate = 78
        px = x + (card_w - plate) / 2
        py = y + 16
        lx = px + (plate - logo) / 2
        ly = py + (plate - logo) / 2
        parts.append(
            f'<g>'
            f'<rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="10" fill="{t["panel"]}" stroke="{stroke}" stroke-width="1.4">'
            f'<animate attributeName="stroke-opacity" values="0.35;1;0.35" dur="2.2s" begin="{i * 0.12:.2f}s" repeatCount="indefinite"/>'
            f"</rect>"
            f'<rect x="{px:.1f}" y="{py:.1f}" width="{plate}" height="{plate}" rx="8" fill="{t["plate"]}"/>'
            f'{_logo(slug, fill, lx, ly, logo)}'
            f'<text x="{x + card_w / 2:.1f}" y="{y + 128}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{t["ink"]}">{escape(label)}</text>'
            f"</g>"
        )
    parts.append(
        f'<rect x="0" y="0" width="{width}" height="16" fill="{t["cyan"]}" opacity="0.13" pointer-events="none">'
        f'<animate attributeName="y" from="0" to="{height}" dur="3.4s" repeatCount="indefinite"/>'
        f"</rect>"
    )
    labels = ", ".join(label for _, label, _ in STACK)
    return (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" role="img" '
        f'aria-label="Stack logos: {escape(labels)}.">'
        + "".join(parts)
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
