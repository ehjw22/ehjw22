#!/usr/bin/env python3
"""Profile hero. One palette, one moving line, no extra widgets."""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT = "-apple-system,'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

THEMES = {
    "dark": {
        "bg": "#0c0e13",
        "ink": "#f4f6fb",
        "muted": "#8b93a7",
        "line": "#2a3142",
        "accent": "#7ec8e3",
    },
    "light": {
        "bg": "#f6f7f9",
        "ink": "#12141a",
        "muted": "#5c6578",
        "line": "#d5dbe6",
        "accent": "#0b6f8a",
    },
}


def build_hero(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 440
    works = ["Wellness App", "Restaurant Ordering", "SP Scream Fest", "Degree Pathways"]
    cols = []
    for i, name in enumerate(works):
        x = 64 + i * 280
        cols.append(
            f'<text x="{x}" y="360" font-family="{MONO}" font-size="12" fill="{t["accent"]}">0{i + 1}</text>'
            f'<text x="{x}" y="392" font-family="{FONT}" font-size="18" font-weight="600" fill="{t["ink"]}">{escape(name)}</text>'
        )
        if i:
            cols.append(f'<line x1="{x - 24}" y1="340" x2="{x - 24}" y2="400" stroke="{t["line"]}"/>')
    phrase = "Full-stack products and data projects"
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Evan Huang. Year 2, Diploma in IT, AI and Analytics, Singapore Polytechnic. Full-stack products and data projects.">
  <rect width="{W}" height="{H}" fill="{t['bg']}"/>
  <rect x="28" y="28" width="{W - 56}" height="{H - 56}" fill="none" stroke="{t['line']}"/>
  <line x1="64" y1="68" x2="64" y2="68" stroke="{t['accent']}" stroke-width="2">
    <animate attributeName="x2" values="64;196;196" keyTimes="0;0.4;1" dur="2.4s" fill="freeze"/>
  </line>
  <text x="64" y="96" font-family="{MONO}" font-size="13" letter-spacing="2.4" fill="{t['muted']}">SINGAPORE POLYTECHNIC</text>
  <text x="64" y="176" font-family="{FONT}" font-size="64" font-weight="600" fill="{t['ink']}">Evan Huang</text>
  <text x="64" y="216" font-family="{FONT}" font-size="22" fill="{t['muted']}">Diploma in IT, AI and Analytics</text>
  <text x="64" y="250" font-family="{MONO}" font-size="14" fill="{t['accent']}">Year 2  ·  April 2025 to April 2028</text>
  <defs>
    <clipPath id="{theme}-type">
      <rect x="64" y="268" height="28" width="0">
        <animate attributeName="width" from="0" to="420" dur="2.2s" begin="0.35s" fill="freeze"/>
      </rect>
    </clipPath>
  </defs>
  <text x="64" y="290" clip-path="url(#{theme}-type)" font-family="{FONT}" font-size="18" fill="{t['ink']}">{escape(phrase)}</text>
  <rect x="64" y="274" width="2" height="18" fill="{t['accent']}">
    <animate attributeName="x" from="64" to="430" dur="2.2s" begin="0.35s" fill="freeze"/>
    <animate attributeName="opacity" values="1;0;1" dur="1s" begin="2.6s" repeatCount="indefinite"/>
  </rect>
  <line x1="64" y1="324" x2="{W - 64}" y2="324" stroke="{t['line']}"/>
  {''.join(cols)}
  <g>
    <text x="1036" y="148" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2.2" fill="{t['muted']}">YEAR</text>
    <text x="1136" y="196" text-anchor="end" font-family="{FONT}" font-size="56" font-weight="600" fill="{t['ink']}">2</text>
    <line x1="1008" y1="214" x2="1136" y2="214" stroke="{t['line']}"/>
    <circle cx="1008" cy="214" r="4" fill="{t['accent']}">
      <animate attributeName="cx" values="1008;1136;1008" dur="6s" repeatCount="indefinite"/>
    </circle>
  </g>
</svg>
'''


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        path = ASSETS / f"hero-{theme}.svg"
        path.write_text(build_hero(theme), encoding="utf-8")
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
