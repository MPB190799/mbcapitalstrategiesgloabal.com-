#!/usr/bin/env python3
"""Fügt Blog-Artikeln ohne externe Quellen eine Box "Quellen & Primärdaten" hinzu.

Verlinkt werden NUR
  - die offizielle Investor-Relations- bzw. Unternehmensseite von Unternehmen,
    die im Artikel mindestens 2x (oder im Titel) genannt werden, und
  - im Text namentlich genannte Daten-/Nachrichtenquellen (EIA, IEA, OPEC, Fed …).
Alle URLs in sources.json wurden am 02.12.2026 per Browser-Abruf geprüft.

Idempotent (Marker <!-- mb-sources -->). Artikel, die schon externe Quellen
verlinken, werden übersprungen.

Nutzung im Repo-Root:
    python3 .claude/scripts/add-sources.py              # alle blog/*.html
    python3 .claude/scripts/add-sources.py blog/x.html  # einzelne Dateien
"""
import glob
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = json.load(open(os.path.join(HERE, "sources.json"), encoding="utf-8"))
MARK = "<!-- mb-sources -->"
MAX_ITEMS = 8

# Links, die KEINE Quelle sind (eigene Seiten, Social, Broker/Affiliate, Tools)
NOT_SOURCE = re.compile(
    r"mbcapitalstrategies|youtube|youtu\.be|linkedin|buymeacoffee|scalable|trade\.re|wise\.com|"
    r"investing-referral|binance|coinbase|debitum|parqet|amzn|amazon|google|twitter|x\.com|"
    r"facebook|instagram|tiktok|pxf\.io|awin|qualityclick"
)

TEXT = {
    "de": {
        "head": "Quellen &amp; Primärdaten",
        "intro": "Offizielle Quellen zu den hier besprochenen Unternehmen und Daten – zum Nachprüfen der Zahlen:",
        "co": "Investor Relations",
        "home": "Unternehmensseite",
    },
    "en": {
        "head": "Sources &amp; primary data",
        "intro": "Official sources for the companies and data discussed here – to verify the numbers yourself:",
        "co": "investor relations",
        "home": "company website",
    },
}


def visible_text(src):
    body = src[src.find("<body"):]
    body = re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", body, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]+>", " ", body))


def process(path):
    src = open(path, encoding="utf-8").read()
    if MARK in src or 'http-equiv="refresh"' in src or 'name="robots" content="noindex' in src:
        return None
    body = src[src.find("<body"):]
    ext = [l for l in re.findall(r'href="(https?://[^"]+)"', body) if not NOT_SOURCE.search(l)]
    if ext:
        return None
    lang = "en" if re.search(r'<html[^>]*lang="en', src) else "de"
    T = TEXT[lang]
    text = visible_text(src)
    title = html.unescape((re.search(r"<title>([^<]*)</title>", src) or [None, ""])[1])

    hits = []
    for key, s in SOURCES.items():
        rx = re.compile(s["rx"])
        n = len(rx.findall(text)) + len(re.findall(r"\(" + re.escape(key) + r"[\),;: ]", text))
        if s["kind"] == "co":
            if rx.search(title):
                hits.append((0, -n, key))  # Hauptunternehmen aus dem Titel zuerst
            elif n >= 2:
                hits.append((1, -n, key))
        elif n >= 1:
            hits.append((2, -n, key))
    if not hits:
        return 0
    hits.sort()
    items = []
    for _, _, key in hits[:MAX_ITEMS]:
        s = SOURCES[key]
        if s["kind"] == "co":
            url_path = re.sub(r"^https?://[^/]+", "", s["url"]).strip("/")
            ir_host = re.match(r"https?://(investors?|ir)\.", s["url"])
            suffix = T["home"] if url_path in ("", "en", "en-IT/home.html") and not ir_host else T["co"]
            label = f'{html.escape(s["name"])} – {suffix}'
        else:
            label = html.escape(s.get("name_en", s["name"]) if lang == "en" else s["name"])
        items.append(
            f'<li><a href="{s["url"]}" target="_blank" rel="noopener noreferrer">{label}</a></li>'
        )
    box = (
        f'{MARK}\n<aside class="mb-sources" aria-label="{T["head"]}">'
        f'<h2>{T["head"]}</h2><p>{T["intro"]}</p><ul>{"".join(items)}</ul></aside>\n'
    )

    # Einfügepunkt: vor dem Disclaimer, sonst vor "Verwandte Artikel", sonst Ende des Artikels
    anchors = [
        r'<p[^>]*>\s*<em>\s*Keine Anlageberatung',
        r'<div[^>]*class="[^"]*disclaimer',
        r'<p[^>]*class="[^"]*disclaimer',
        r'<div class=["\']related-articles',
        r'<section[^>]*class=["\'][^"\']*related',
        r"</article>",
        r"</main>",
    ]
    start = src.find("<body")
    pos = None
    for a in anchors:
        m = re.search(a, src[start:], re.I)
        if m:
            pos = start + m.start()
            break
    if pos is None:
        return 0
    src = src[:pos] + box + src[pos:]
    open(path, "w", encoding="utf-8").write(src)
    return len(items)


def main():
    files = sys.argv[1:] or sorted(glob.glob("blog/*.html"))
    files = [f for f in files if not re.search(r"(^|/)(index|archiv)\.html$", f)]
    done = skipped = empty = 0
    for f in files:
        r = process(f)
        if r is None:
            skipped += 1
        elif r == 0:
            empty += 1
            print("ohne Treffer:", f)
        else:
            done += 1
    print(f"{done} Artikel mit Quellen-Box, {empty} ohne passende Quelle, {skipped} übersprungen")


if __name__ == "__main__":
    main()
