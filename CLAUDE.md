# CLAUDE.md — MB Capital Strategies Global

English-language static site (`mbcapitalstrategiesglobal.com`, GitHub Pages, custom domain via `CNAME`).
Sister site of the German `mbcapitalstrategies.com` — **own content, own visual identity** (see below).
No build step: pages are served as-is from the repo root.

## Design System "Ink & Champagne" (since Dec 2026)

- **`/css/glass-global.css`** is the unified design layer for **all sub pages** (not `index.html`).
  It must be the **last** stylesheet before `</head>`:
  `<link rel="stylesheet" href="/css/glass-global.css?v=1">`
- Identity (deliberately distinct from the German site's bright gold on black):
  ink-navy base `#060a14`, steel-blue light/inline links `#8fb3e8`, champagne accent `#cfb06a`,
  H1 in Cormorant Garamond 600, body in Outfit. Glass surfaces with cool tint.
- Selectors start with `html body` so they beat page-level `<style>` rules. New pages need no own color tokens.
- Accessibility built in: `prefers-reduced-transparency`, `prefers-reduced-motion`, `prefers-contrast`,
  `@supports` fallback without `backdrop-filter`, focus rings, 44px touch targets.
  Real blur only from 700px up (phone performance).
- **Rollout/update:** `python3 add_glass_css.py` (idempotent). Bump `VERSION` in the script after CSS changes.
  The script also fixes the consent snippet if `var mbcsEnExistingConsent = …` sits outside a `<script>` tag
  (it was rendered as visible text on ~110 pages).

- Replaces the former "Glow" article layer (`glow.css`/`glow.js`, disabled 2026-12-02). Do **not** run `apply-glow.py`.
- Pages without an imprint link get a standard footer (`.mbg-footer`) from `add_glass_css.py`.

## Navigation

- One canonical navbar for every sub page: **`assets/nav-canonical.html`** (absolute URLs).
- Change the nav there, then run `python3 unify_nav.py` — it replaces the leading nav block of every page
  (all legacy variants) and inserts it where none existed.
- Pages whose layout wasn't built for a fixed bar get `class="navbar mbg-sticky"` (sticky instead of fixed).
- Pages without `main.js` load **`/js/mbg-nav.js`** (menu toggle + dropdowns only — no tracking, no consent).
- Breakpoints: full bar ≥1200px; off-canvas menu below (tablets included).

## Content & AdSense notes

- Content must add original value over the German site (own intros, US/international angle) —
  translated 1:1 copies risk "replicated content" judgements. Design similarity is not the issue; content is.
- Keep `hreflang` pairs with the German site intact.
- Redirect stubs (`meta refresh`) carry no AdSense tag and are not listed in sitemaps.

## CI

`.github/workflows/pr-check.yml` runs `.github/scripts/validate-changed.py` on changed HTML
(JSON-LD validity, nested anchors, dead internal links). Run it locally before pushing:
`python3 .github/scripts/validate-changed.py $(git diff --name-only | grep '\.html$')`
