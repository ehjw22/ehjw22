#!/usr/bin/env python3
"""Build a local preview.html for the profile README (not for GitHub).

Renders README.md with GitHub-ish styling, resolves <picture> light/dark SVGs,
and adds a theme switcher. Output: preview.html at repo root (gitignored).

Usage:
  python scripts/generate_preview.py
  python scripts/generate_preview.py --serve
  python scripts/generate_preview.py --open
"""
from __future__ import annotations

import argparse
import html
import http.server
import re
import socketserver
import sys
import webbrowser
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
OUT = ROOT / "preview.html"

PICTURE_RE = re.compile(
    r"<picture>\s*"
    r'<source[^>]*srcset="([^"]+)"[^>]*/>\s*'
    r"<img\s+([^>]*?)src=\"([^\"]+)\"([^>]*)>\s*"
    r"</picture>",
    re.IGNORECASE | re.DOTALL,
)

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def inline_md(text: str) -> str:
    parts: list[str] = []
    pos = 0
    for m in LINK_RE.finditer(text):
        parts.append(escape(text[pos : m.start()]))
        label, href = m.group(1), m.group(2)
        parts.append(f'<a href="{html.escape(href, quote=True)}">{escape(label)}</a>')
        pos = m.end()
    parts.append(escape(text[pos:]))
    return "".join(parts)


def render_readme(raw: str) -> str:
    out: list[str] = []
    in_code = False
    code_lang = ""
    code_buf: list[str] = []

    for line in raw.splitlines():
        if line.startswith("```"):
            if not in_code:
                in_code = True
                code_lang = line[3:].strip()
                code_buf = []
            else:
                in_code = False
                body = escape("".join(code_buf))
                lang = escape(code_lang) if code_lang else ""
                cls = f' class="language-{lang}"' if lang else ""
                out.append(f"<pre><code{cls}>{body}</code></pre>\n")
            continue
        if in_code:
            code_buf.append(line + "\n")
            continue

        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("## "):
            out.append(f"<h2>{escape(stripped[3:])}</h2>\n")
        elif stripped.startswith("### "):
            out.append(f"<h3>{escape(stripped[4:])}</h3>\n")
        elif stripped.startswith("<"):
            out.append(line + "\n")
        else:
            out.append(f"<p>{inline_md(stripped)}</p>\n")

    return transform_pictures("".join(out))


def transform_pictures(html: str) -> str:
    def repl(match: re.Match[str]) -> str:
        light_src = match.group(1)
        before_src = match.group(2).strip()
        dark_src = match.group(3)
        after_src = match.group(4).strip()
        if after_src.endswith("/"):
            after_src = after_src[:-1].rstrip()
        attrs = " ".join(p for p in (before_src, f'src="{dark_src}"', after_src) if p)
        return (
            f"<img {attrs} "
            f'data-preview-light="{light_src}" data-preview-dark="{dark_src}" '
            f'class="preview-theme-img">'
        )

    return PICTURE_RE.sub(repl, html)


GITHUB_CSS = """
:root {
  color-scheme: light dark;
  --bg: #ffffff;
  --fg: #1f2328;
  --muted: #59636e;
  --border: #d1d9e0;
  --link: #0969da;
  --code-bg: #f6f8fa;
  --btn-bg: #f6f8fa;
  --btn-active: #0969da;
  --btn-fg: #1f2328;
}
:root[data-preview-theme="dark"] {
  color-scheme: dark;
  --bg: #0d1117;
  --fg: #e6edf3;
  --muted: #9198a1;
  --border: #3d444d;
  --link: #4493f8;
  --code-bg: #161b22;
  --btn-bg: #21262d;
  --btn-active: #4493f8;
  --btn-fg: #e6edf3;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-preview-theme="light"]) {
    color-scheme: dark;
    --bg: #0d1117;
    --fg: #e6edf3;
    --muted: #9198a1;
    --border: #3d444d;
    --link: #4493f8;
    --code-bg: #161b22;
    --btn-bg: #21262d;
    --btn-active: #4493f8;
    --btn-fg: #e6edf3;
  }
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
  font-size: 16px;
  line-height: 1.5;
  background: var(--bg);
  color: var(--fg);
}
.preview-bar {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
  border-bottom: 1px solid var(--border);
  background: var(--bg);
  font-size: 14px;
}
.preview-bar strong { color: var(--muted); font-weight: 600; }
.preview-bar button {
  font: inherit;
  cursor: pointer;
  padding: 4px 12px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--btn-bg);
  color: var(--btn-fg);
}
.preview-bar button[aria-pressed="true"] {
  border-color: var(--btn-active);
  color: var(--btn-active);
  font-weight: 600;
}
.preview-bar a { color: var(--link); }
.markdown-body {
  max-width: 1012px;
  margin: 0 auto;
  padding: 24px 32px 48px;
}
.markdown-body a { color: var(--link); text-decoration: none; }
.markdown-body a:hover { text-decoration: underline; }
.markdown-body h2 {
  font-size: 1.5em;
  margin-top: 1.5em;
  margin-bottom: 0.5em;
  padding-bottom: 0.3em;
  border-bottom: 1px solid var(--border);
}
.markdown-body p { margin: 0.75em 0; }
.markdown-body details {
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 0.5em 1em;
  margin: 0.75em 0;
}
.markdown-body summary { cursor: pointer; font-weight: 600; }
.markdown-body pre {
  background: var(--code-bg);
  border-radius: 6px;
  padding: 16px;
  overflow: auto;
  font-size: 85%;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}
.markdown-body code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 85%;
}
.markdown-body img.preview-theme-img,
.markdown-body img { max-width: 100%; height: auto; }
"""

THEME_JS = """
(function () {
  var root = document.documentElement;
  var buttons = document.querySelectorAll('[data-preview-mode]');
  var STORAGE = 'line22-preview-theme';

  function applyMode(mode) {
    if (mode === 'system') {
      root.removeAttribute('data-preview-theme');
    } else {
      root.setAttribute('data-preview-theme', mode);
    }
    document.querySelectorAll('.preview-theme-img').forEach(function (img) {
      var light = img.getAttribute('data-preview-light');
      var dark = img.getAttribute('data-preview-dark');
      if (!light || !dark) return;
      var useLight =
        mode === 'light' ||
        (mode === 'system' && window.matchMedia('(prefers-color-scheme: light)').matches);
      img.src = useLight ? light : dark;
    });
    buttons.forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.getAttribute('data-preview-mode') === mode ? 'true' : 'false');
    });
    try { localStorage.setItem(STORAGE, mode); } catch (e) {}
  }

  buttons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      applyMode(btn.getAttribute('data-preview-mode'));
    });
  });

  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function () {
    var stored = '';
    try { stored = localStorage.getItem(STORAGE) || 'system'; } catch (e) { stored = 'system'; }
    if (stored === 'system') applyMode('system');
  });

  var initial = 'system';
  try { initial = localStorage.getItem(STORAGE) || 'system'; } catch (e) {}
  applyMode(initial);
})();
"""


def build_page(body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Line 22 profile preview</title>
  <style>{GITHUB_CSS}</style>
</head>
<body>
  <div class="preview-bar" role="toolbar" aria-label="Preview theme">
    <strong>Line 22 preview</strong>
    <span style="color: var(--muted)">(local only — not on GitHub)</span>
    <button type="button" data-preview-mode="light" aria-pressed="false">Light</button>
    <button type="button" data-preview-mode="dark" aria-pressed="false">Dark</button>
    <button type="button" data-preview-mode="system" aria-pressed="true">System</button>
    <a href="https://github.com/ehjw22/ehjw22">Live profile repo</a>
  </div>
  <article class="markdown-body">
{body_html}
  </article>
  <script>{THEME_JS}</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate local profile README preview.html")
    parser.add_argument(
        "--readme",
        type=Path,
        default=README,
        help="README to preview (default: repo README.md)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=OUT,
        help="Output HTML path (default: preview.html)",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="After generating, serve the repo root over HTTP (fixes some browser file:// limits)",
    )
    parser.add_argument("--port", type=int, default=8765, help="Port for --serve (default: 8765)")
    parser.add_argument(
        "--open",
        action="store_true",
        help="Open preview in the default browser (implies --serve)",
    )
    args = parser.parse_args(argv)

    if not args.readme.is_file():
        print(f"README not found: {args.readme}", file=sys.stderr)
        return 1

    raw = args.readme.read_text(encoding="utf-8")
    page = build_page(render_readme(raw))
    args.out.write_text(page, encoding="utf-8")
    print(f"Wrote {args.out}")

    if args.open:
        args.serve = True

    if args.serve:
        url = f"http://127.0.0.1:{args.port}/preview.html"

        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw):
                super().__init__(*a, directory=str(ROOT), **kw)

        socketserver.TCPServer.allow_reuse_address = True
        with socketserver.TCPServer(("127.0.0.1", args.port), Handler) as httpd:
            print(f"Serving {ROOT} at {url}")
            print("Press Ctrl+C to stop.")
            if args.open:
                webbrowser.open(url)
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print()
    elif args.open:
        webbrowser.open(args.out.as_uri())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())