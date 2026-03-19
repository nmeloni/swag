# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What is SWAG

SWAG is a Python static site generator for academic websites. It converts Markdown content to HTML using a theme system (templates + CSS) and auto-generates JSON indexes from front matter.

## Installation & Setup

```bash
python3 setup.py    # Installs dependencies (markdown, pygments), creates symlink in ~/.local/bin
```

Requirements: Python 3.8+, `markdown`, `pygments`.

## Commands

```bash
swag --init          # Generate a config.ini template in the current directory
swag --build         # Build the website into output/
swag --serve         # Start dev server (default port 8000)
swag --serve -p 8080 # Start dev server on a specific port
swag --themes        # List available themes
```

## Architecture

Three core modules in `swag/src/`:

- **`static_site_generator.py`** — Orchestrator. Reads `config.ini`, copies theme CSS + shared JS, **auto-generates JSON indexes** from front matter, processes all markdown files. Assets dir is resolved from `__file__` (no hardcoded path needed in config).
- **`markdown_parser.py`** — Wraps the `markdown` library with `extra`, `codehilite`, and `toc` extensions. Returns `(html, toc, toc_tokens)`.
- **`template_engine.py`** — Minimal template engine using `{{variable}}` substitution with template caching. Unused variables are stripped from output.

Entry point: `swag/swag.py` (CLI via `getopt`).

## Theme System

Themes live in `assets/themes/<name>/`:
```
assets/themes/
├── default/          # Current academic theme (blue header banner, grid cards)
│   ├── templates/
│   │   ├── accueil.html   # Homepage layout (photo, HAL publications, contact)
│   │   └── default.html   # Standard page layout
│   └── css/
│       └── style.css
└── minimal/          # Clean, lightweight academic theme
    ├── templates/
    └── css/
```

Shared assets (used by all themes):
- `assets/css/codehighlight/` — Pygments syntax highlight themes (zenburn, monokai, vs, etc.)
- `assets/js/` — Shared JavaScript modules

The active theme is set in `config.ini` under `[GENERAL] theme: default`.

## Site Project Structure

A SWAG site project requires:
```
config.ini          # Site metadata (see template from swag --init)
content/            # Markdown source files
  index.md          # Homepage (front matter: template: accueil.html, js: accueil.js)
  blog/
    index.md        # Blog listing page (front matter: js: blog.js, menu_order: N)
    article.md      # Front matter: title, date (DD/MM/YYYY)
  enseignement/
    index.md        # Course listing (front matter: js: enseignement.js, menu_order: N)
    cours.md        # Front matter: title, year, thumbnail
  software/
    index.md        # Software listing (front matter: js: software.js, menu_order: N)
    project.md      # Front matter: title, year, thumbnail
data/               # Static assets (images, PDFs, etc.) — copied as-is to output/data/
output/             # Generated site (auto-created by --build, deploy this directory)
```

## Front Matter

Files use YAML-style front matter between `---` delimiters. Common fields:

| Field | Description |
|---|---|
| `template` | HTML template to use (default: `default.html`) |
| `js` | JS file to load, e.g. `blog.js` (resolved to `/assets/js/<file>`) |
| `highlightcss` | Syntax highlight theme override (default from config) |
| `titre` | Section label in the nav menu |
| `menu_order` | Integer for menu ordering (lower = earlier) |
| `title` | Used for JSON index entries (blog, courses, software) |
| `date` | Blog post date in `DD/MM/YYYY` format |
| `year` | Course/software year (integer) |
| `thumbnail` | Image path for grid cards, e.g. `/data/img/algo.png` |

## JSON Auto-Generation

The `[JSON_INDEXES]` section in `config.ini` maps section directories to JSON output files:
```ini
[JSON_INDEXES]
blog: blog.json
enseignement: cours.json
software: software.json
```

On each build, SWAG scans `content/<section>/*.md` (excluding `index.md`), extracts their front matter, adds a computed `url` field, and writes `output/data/json/<file>.json`. **Never edit these JSON files manually** — edit the `.md` front matter instead.

## HAL Publications Integration

The `hal_id` in `config.ini` is passed to templates as `{{hal_id}}` and written into a `<meta name="hal-id">` tag. The JS files `accueil.js` and `recherche.js` read this tag to query the HAL API client-side.

## Adding Content

- **New blog post**: Create `content/blog/my-article.md` with `title` and `date` in front matter. Run `swag --build`. Done.
- **New course**: Create `content/enseignement/mon-cours.md` with `title`, `year`, `thumbnail`. Run `swag --build`.
- **New software project**: Create `content/software/mon-projet.md` with `title`, `year`, `thumbnail`. Run `swag --build`.
