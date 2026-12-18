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
    W, H = 1200, 480
    facts = [
        ("01", "School", "Singapore Polytechnic"),
        ("02", "Programme", "SPOT, Year 2"),
        ("03", "Next", "Internship, March 2027"),
    ]
    cols = []
    for i, (num, label, value) in enumerate(facts):
        x = 64 + i * 360
        cols.append(
            f'<text x="{x}" y="392" font-family="{MONO}" font-size="12" fill="{t["accent"]}">{num}</text>'
            f'<text x="{x + 36}" y="392" font-family="{MONO}" font-size="12" letter-spacing="1.4" fill="{t["muted"]}">{escape(label.upper())}</text>'
            f'<text x="{x}" y="424" font-family="{FONT}" font-size="18" font-weight="600" fill="{t["ink"]}">{escape(value)}</text>'
        )
        if i:
            cols.append(f'<line x1="{x - 28}" y1="372" x2="{x - 28}" y2="432" stroke="{t["line"]}"/>')
    phrase = "Open to a software engineering internship from March 2027"
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Evan Huang. Diploma in IT, AI and Analytics, Singapore Polytechnic. Open to a software engineering internship from March 2027.">
  <rect width="{W}" height="{H}" fill="{t['bg']}"/>
  <rect x="28" y="28" width="{W - 56}" height="{H - 56}" fill="none" stroke="{t['line']}"/>
  <line x1="64" y1="72" x2="220" y2="72" stroke="{t['accent']}" stroke-width="2">
    <animate attributeName="x2" values="64;220;220" keyTimes="0;0.35;1" dur="2.8s" fill="freeze" repeatCount="1"/>
  </line>
  <text x="64" y="100" font-family="{MONO}" font-size="13" letter-spacing="2.6" fill="{t['muted']}">SINGAPORE POLYTECHNIC</text>
  <text x="64" y="188" font-family="{FONT}" font-size="64" font-weight="600" fill="{t['ink']}">Evan Huang</text>
  <text x="64" y="232" font-family="{FONT}" font-size="22" fill="{t['muted']}">Diploma in IT, AI and Analytics</text>
  <text x="64" y="268" font-family="{MONO}" font-size="14" fill="{t['accent']}">Year 2  ·  SPOT  ·  April 2025 to April 2028</text>
  <defs>
    <clipPath id="{theme}-type">
      <rect x="64" y="292" height="32" width="0">
        <animate attributeName="width" from="0" to="560" dur="2.6s" begin="0.4s" fill="freeze"/>
      </rect>
    </clipPath>
  </defs>
  <text x="64" y="316" clip-path="url(#{theme}-type)" font-family="{FONT}" font-size="18" fill="{t['ink']}">{escape(phrase)}</text>
  <rect x="64" y="300" width="2" height="20" fill="{t['accent']}">
    <animate attributeName="x" from="64" to="620" dur="2.6s" begin="0.4s" fill="freeze"/>
    <animate attributeName="opacity" values="1;0;1" dur="1s" begin="3s" repeatCount="indefinite"/>
  </rect>
  <line x1="64" y1="352" x2="{W - 64}" y2="352" stroke="{t['line']}"/>
  {''.join(cols)}
  <g>
    <line x1="1048" y1="120" x2="1048" y2="300" stroke="{t['line']}"/>
    <circle cx="1048" cy="120" r="5" fill="{t['accent']}">
      <animate attributeName="cy" values="120;300;120" dur="7s" repeatCount="indefinite"/>
    </circle>
    <text x="1048" y="332" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{t['muted']}">2027</text>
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
