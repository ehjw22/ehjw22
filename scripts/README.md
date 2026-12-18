# Profile art

Python standard library only. The icon files are already in `assets/icons`.

Stack marks are [Simple Icons](https://simpleicons.org) (CC0), except Matplotlib, which is the [Devicon](https://devicon.dev) logo (MIT).

## The year graph

```bash
python scripts/generate_contributions.py --user ehjw22 --out-dir assets
```

Writes `assets/year-dark.svg` and `assets/year-light.svg`.

- With `GITHUB_TOKEN` or `GH_TOKEN`, it uses the GitHub GraphQL API.
- Otherwise it reads the public calendar at `https://github.com/users/ehjw22/contributions`.

The daily Action (`.github/workflows/update-traffic-control.yml`) runs the same command and commits the SVGs when they change.

In the `ehjw22/ehjw22` repository, set **Settings, Actions, General, Workflow permissions** to **Read and write permissions**, or the Action can redraw the files but cannot push.

You can also run it from the **Actions** tab (`workflow_dispatch`).

## Hero and stack

```bash
python scripts/generate_art.py
```

Rewrites `assets/hero-*.svg` and `assets/stack-*.svg`. No network.

## Local preview

```bash
python scripts/generate_preview.py --open
```

Writes `preview.html` at the repo root (gitignored) and opens it. **Light**, **Dark**, and **System** swap the same SVG pairs the profile uses.
