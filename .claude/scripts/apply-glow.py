#!/usr/bin/env python3
"""Bindet die Glow-Design-Schicht (/assets/css/glow.css + /assets/js/glow.js)
in Blog-Artikel ein. Idempotent: bereits versorgte Seiten werden übersprungen.

Nutzung (im Repo-Root):
    python3 .claude/scripts/apply-glow.py            # blog/*.html
    python3 .claude/scripts/apply-glow.py blog/x.html  # einzelne Dateien

Für neue, automatisch generierte Artikel einfach nach dem Erzeugen erneut
ausführen (oder die zwei Zeilen direkt ins Generator-Template übernehmen).
Weiterleitungs-Stubs (meta refresh) werden ausgelassen.
"""
import glob
import re
import sys

VERSION = "1"
CSS = f'<link rel="stylesheet" href="/assets/css/glow.css?v={VERSION}" data-mbg>'
JS = f'<script src="/assets/js/glow.js?v={VERSION}" defer data-mbg></script>'


def apply(path):
    with open(path, encoding="utf-8") as f:
        html = f.read()
    if 'http-equiv="refresh"' in html or "data-mbg" in html:
        return False
    if "</head>" not in html or "</body>" not in html:
        return False
    html = html.replace("</head>", f"{CSS}\n</head>", 1)
    # letztes </body> (falls Code-Beispiele "</body>" enthalten)
    idx = html.rfind("</body>")
    html = html[:idx] + f"{JS}\n" + html[idx:]
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return True


def main():
    files = sys.argv[1:] or sorted(glob.glob("blog/*.html"))
    files = [f for f in files if not re.search(r"(^|/)index\.html$", f)]
    changed = sum(apply(f) for f in files)
    print(f"{changed} Dateien aktualisiert, {len(files) - changed} übersprungen")


if __name__ == "__main__":
    main()
