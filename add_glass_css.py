#!/usr/bin/env python3
"""
add_glass_css.py — binds the global glass design system (/css/glass-global.css) auf allen
Unterseiten ein und repariert den Consent-Snippet-Bug.

- Fügt <link rel="stylesheet" href="/css/glass-global.css?v=N"> als LETZTES Stylesheet
  vor </head> ein (bzw. vor <body>, falls </head> fehlt).
- Übersprungen: index.html (Startseite hat eigenes Design), Redirect-Stubs (meta refresh),
  Google-Verifikationsdateien.
- Idempotent: vorhandener Link wird nur auf die aktuelle Version gesetzt.
- Consent-Fix: Eine Zeile `var mbcsEnExistingConsent = ...;` die AUSSERHALB eines <script>
  steht (direkt nach dem gtag-Loader), wird in <script>…</script> eingeschlossen. Sonst
  wirft der folgende gtag('consent','default',…)-Aufruf einen ReferenceError und die Zeile
  erscheint als sichtbarer Text.

Aufruf: python3 add_glass_css.py   (aus dem Repo-Root)
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
VERSION = 2
LINK = f'<link rel="stylesheet" href="/css/glass-global.css?v={VERSION}">'
LINK_RE = re.compile(r'<link rel="stylesheet" href="/css/glass-global\.css\?v=\d+">')
BARE_CONSENT_LINE_RE = re.compile(r'^([ \t]*)(var mbcsEnExistingConsent = \(function\(\)\{.*?\}\)\(\);)[ \t]*$', re.M)
# Inline-Skripte alter Kopfzeilen, die auf entfernte Nav-Elemente zugreifen -> null-sicher
NAV_JS_RE = re.compile(r"document\.getElementById\('(navHamburger|navMobile|navToggle)'\)\.addEventListener\(")


def outside_script(html, pos):
    """True, wenn pos nicht innerhalb eines <script>…</script>-Blocks liegt."""
    last_open = html.rfind('<script', 0, pos)
    if last_open < 0:
        return True
    return html.rfind('</script>', last_open, pos) >= 0


def fix_bare_consent(html):
    out, last = [], 0
    for m in BARE_CONSENT_LINE_RE.finditer(html):
        if outside_script(html, m.start()):
            out.append(html[last:m.start()] + m.group(1) + '<script>' + m.group(2) + '</script>')
            last = m.end()
    out.append(html[last:])
    return ''.join(out)
FOOTER_HTML = """<footer class="mbg-footer">
  <div class="mbg-footer-inner">
    <div><strong>MB Capital Strategies <span>Global</span></strong>
      <p>Independent research on cash flow from shipping, mining, energy and pipelines. Not investment advice.</p></div>
    <nav aria-label="Explore"><a href="/pages/blog.html">Research</a><a href="/pages/portfolio.html">Portfolio</a><a href="/pages/calculators.html">Calculators</a><a href="/pages/glossary.html">Glossary</a><a href="/pages/about.html">About</a></nav>
    <nav aria-label="Legal"><a href="/pages/imprint.html">Imprint</a><a href="/pages/privacy.html">Privacy</a><a href="/pages/disclaimer.html">Disclaimer</a><a href="/pages/affiliate-disclosure.html">Affiliate disclosure</a></nav>
  </div>
  <div class="mbg-footer-bottom">&copy; 2026 MB Capital Strategies &middot; Marco Bozem &middot; Not investment advice. All information without guarantee.</div>
</footer>"""
SKIP_DIRS = {'.git', 'node_modules', '.claude', '.github'}


def should_skip(rel, html):
    if rel == 'index.html' or rel.startswith('assets' + os.sep):
        return True
    if re.match(r'google[0-9a-f]+\.html$', os.path.basename(rel)):
        return True
    if 'http-equiv="refresh"' in html:
        return True
    return False


def process(path, rel):
    with open(path, encoding='utf-8') as f:
        html = f.read()
    if should_skip(rel, html):
        return None
    orig = html

    # Consent-Snippet reparieren
    html = fix_bare_consent(html)
    html = NAV_JS_RE.sub(lambda m: "(document.getElementById('%s')||{addEventListener:function(){}}).addEventListener(" % m.group(1), html)

    # Imprint must be easy to reach on every page: add a standard footer where missing
    if 'imprint' not in html.lower() and 'impressum' not in html.lower() and '</body>' in html:
        idx = html.rfind('</body>')
        html = html[:idx] + FOOTER_HTML + '\n' + html[idx:]

    # Verwaiste Tags der stillgelegten Glow-Schicht entfernen (Dateien existieren nicht mehr)
    html = re.sub(r'\n?<link[^>]+/assets/css/glow\.css[^>]*>', '', html)
    html = re.sub(r'\n?<script[^>]+/assets/js/glow\.js[^>]*></script>', '', html)

    # Helle Inline-Boxen (#f8f9fa/#fff3cd) passen nicht ins dunkle Theme (heller Text auf Hell)
    html = re.sub(r'background:\s*#f8f9fa;', 'background:rgba(212,175,55,0.06);border-radius:10px;', html, flags=re.I)
    html = re.sub(r'background:\s*#fff3cd;', 'background:rgba(212,175,55,0.08);', html, flags=re.I)

    # Glass-CSS einbinden / Version aktualisieren
    if LINK_RE.search(html):
        html = LINK_RE.sub(LINK, html)
    elif '</head>' in html:
        html = html.replace('</head>', LINK + '\n</head>', 1)
    elif '<body' in html:
        html = html.replace('<body', LINK + '\n<body', 1)
    else:
        print(f'WARN kein </head>/<body>: {rel}', file=sys.stderr)

    if html != orig:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        return True
    return False


def main():
    changed = skipped = same = 0
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith('.html'):
                continue
            path = os.path.join(root, name)
            rel = os.path.relpath(path, BASE)
            r = process(path, rel)
            if r is None:
                skipped += 1
            elif r:
                changed += 1
            else:
                same += 1
    print(f'geändert: {changed}, unverändert: {same}, übersprungen: {skipped}')


if __name__ == '__main__':
    main()
