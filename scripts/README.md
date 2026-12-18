# Line 22 generators

These scripts draw the art for the profile README. They use only the Python standard library.

## Traffic control (contribution history)

```bash
python scripts/generate_contributions.py --user ehjw22 --out-dir assets
```

- If `GITHUB_TOKEN` (or `GH_TOKEN`) is set, the script uses the GitHub GraphQL API.
- Otherwise it reads the public calendar at `https://github.com/users/ehjw22/contributions`.

The daily Action (`.github/workflows/update-traffic-control.yml`) runs the same command with `secrets.GITHUB_TOKEN` and commits `assets/traffic-dark.svg` and `assets/traffic-light.svg` when they change.

### One-time repo setting

In the `ehjw22/ehjw22` repository:

1. Open **Settings → Actions → General**.
2. Under **Workflow permissions**, choose **Read and write permissions**.
3. Save.

Without that, the Action can redraw the SVGs but cannot push the commit.

You can also run it by hand from the **Actions** tab (this workflow is set to `workflow_dispatch`).

## Map, signs, board, tickets

```bash
python scripts/generate_art.py
```

This rewrites the hero, arriving sign, transfers, departure board, and station tickets. It does not need the network.

## Local profile preview

```bash
python scripts/generate_preview.py
```

Writes `preview.html` at the repo root (gitignored). Open it in a browser, or serve over HTTP so relative `assets/` paths load reliably:

```bash
python scripts/generate_preview.py --serve
python scripts/generate_preview.py --open
```

The toolbar can force **Light**, **Dark**, or **System** (matches GitHub’s `<picture>` SVG swap). This is an approximation of github.com’s markdown renderer, not a pixel-perfect copy of your live profile page.
