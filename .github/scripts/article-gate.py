#!/usr/bin/env python3
"""article-gate — Pflichtprüfung für Blog-Artikel VOR dem Push (Flottenregeln 2–7).

WARUM (Vorfall 20.12.2026, blog/vlcc-freight-rates-2026-tanker-stocks.html):
Die Flotte pusht direkt auf main, der PR-Check greift dort nicht. Der Artikel ging live
  - ohne einen einzigen internen Link von einer anderen Seite (nur Sitemap)      → Regel 6
  - mit allen vier "Further Reading"-Links auf noindex-Seiten                    → Regel 6
  - mit Frachtraten-Zahlen, aber ohne einen verlinkten Beleg                     → Regel 5
  - mit einer FAQ-Antwort, die nicht im Artikel steht (FAQ nur im JSON-LD)       → Regel 3
obwohl das Prüf-Sidecar "14/14 PASS" meldete. Dieses Skript prüft genau diese Punkte
mechanisch. Es ersetzt KEINE inhaltliche Faktenprüfung (ob eine Zahl stimmt, kann es
nicht wissen) — es stellt nur sicher, dass die Regeln formal eingehalten sind.

GEPRÜFT WIRD (nur blog/*.html, die indexierbar sind):
  1. Eingehende Links: Eintrag im Archiv pages/blog.html + mind. 1 weitere indexierbare Seite.
  2. Ausgehende interne Links zeigen nicht auf noindex-/Redirect-Seiten.
  3. Artikel mit Kennzahlen ($, %, WS…) verlinkt mind. eine externe Quelle.
  4. Zahlen in Title / Meta-Description / og / twitter stehen auch im sichtbaren Text.
  5. FAQ (JSON-LD): Frage steht sichtbar auf der Seite, jede Zahl der Antwort im Text.
  6. Keine Prozess-Spuren ("Transkript", "Videopaket", Platzhalter).
  7. Keine Übersetzung der deutschen Seite, keine Prüfdaten im HTML (Regeln 4 und 11).
  8. Warnungen: Title > 60 Zeichen; Prüf-Sidecar meldet "pass", Ledger aber "checked: false".

Aufruf (im Repo-Root):
    python3 .github/scripts/article-gate.py blog/neu.html [...]       # alles blockiert
    python3 .github/scripts/article-gate.py --lenient blog/alt.html   # nur Warnungen
Exit 0 = sauber, 1 = Verstoß. Altartikel nur mit --lenient prüfen (Altlasten, siehe
validate-changed.py: ein Gate, das immer rot ist, wird umgangen).
"""
import glob
import html
import json
import os
import re
import sys

ROOT = os.getcwd()
# Seite und Archiv aus dem Repo selbst (21.12.2026), damit dieselbe Datei auf EN und DE laeuft:
# EN = pages/blog.html, DE = blog/archiv.html.
_cname = os.path.join(ROOT, "CNAME")
SITE = "https://" + (open(_cname).read().strip() if os.path.isfile(_cname) else "mbcapitalstrategiesglobal.com")
ARCHIVE = "pages/blog.html" if os.path.isfile(os.path.join(ROOT, "pages/blog.html")) else "blog/archiv.html"
# Rechtliche Pflichtseiten sind absichtlich noindex und muessen trotzdem verlinkt sein
# (Kuendigungsbutton § 312k BGB, Widerruf, AGB). Links darauf sind kein Regel-6-Verstoss.
PFLICHT_NOINDEX = {"vertraege-kuendigen.html", "vertrag-widerrufen.html", "widerrufsbelehrung.html", "agb.html",
                   "impressum.html", "datenschutz.html", "datenschutzerklaerung.html", "404.html"}
# Bewusst noindex gestellte Seiten, die verlinkt bleiben duerfen (Entscheidung Marco 21.12.2026):
# eine Datei je Repo, ein repo-relativer Pfad pro Zeile (z. B. blog/x.html), # = Kommentar.
# Links darauf sind nur noch Warnung, kein Regel-6-Verstoss.
_ok = os.path.join(ROOT, ".github/scripts/article-gate-noindex-ok.txt")
NOINDEX_OK = set()
if os.path.isfile(_ok):
    for _z in open(_ok, encoding="utf-8"):
        _z = _z.split("#", 1)[0].strip().lstrip("/")
        if _z:
            NOINDEX_OK.add(_z)

# Externe Links, die KEINE Quelle sind (wie in .claude/scripts/add-sources.py)
NOT_SOURCE = re.compile(
    r"mbcapitalstrategies|youtube|youtu\.be|linkedin|buymeacoffee|scalable|trade\.re|wise\.com|"
    r"investing\.com|investing-referral|binance|coinbase|debitum|parqet|amzn|amazon|google|"
    r"twitter|x\.com|facebook|instagram|tiktok|pxf\.io|awin|qualityclick|schema\.org|gstatic"
)
TRACES = re.compile(
    r"\btranskript\b|\btranscript\b|videopaket|video package|hier sind die fakten|"
    r"here are the facts|lorem ipsum|\bTODO\b|\{\{|\[placeholder\]|as an ai\b", re.I)
KPI = re.compile(r"[$€£]\s?\d|\d\s?%|\bWS\s?\d", re.I)
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
JSONLD = re.compile(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', re.S | re.I)
HREF = re.compile(r'<a\b[^>]*?\bhref=["\']([^"\'#]+)', re.I)

_cache = {}


def read(path):
    if path not in _cache:
        try:
            _cache[path] = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            _cache[path] = None
    return _cache[path]


def blocked(src):
    """noindex oder Redirect-Stub → darf weder Linkziel noch Linkquelle sein."""
    head = src[:6000]
    return bool(re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', head, re.I)
                or re.search(r'http-equiv=["\']refresh', head, re.I))


def visible(src):
    body = src[src.find("<body"):] if "<body" in src else src
    body = re.sub(r"<(script|style|noscript|nav|footer)\b.*?</\1>", " ", body, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body)))


def nums(text):
    """Zahlen ohne Tausendertrenner; Jahreszahlen zählen nicht als Kennzahl."""
    out = set()
    for n in NUM.findall(text):
        n = n.replace(",", "").rstrip(".")
        if re.fullmatch(r"20[2-3]\d", n):
            continue
        out.add(n)
    return out


def resolve(href, base):
    """Interner Link → Dateipfad relativ zum Repo-Root (oder None für extern)."""
    href = href.split("?")[0].strip()
    if href.startswith(SITE):
        href = href[len(SITE):] or "/"
    if re.match(r"[a-z][a-z0-9+.-]*:", href, re.I) or href.startswith("//"):
        return None
    p = href.lstrip("/") if href.startswith("/") else os.path.normpath(
        os.path.join(os.path.dirname(base), href))
    if p in ("", "."):
        p = "index.html"
    if os.path.isdir(os.path.join(ROOT, p)):
        p = os.path.join(p, "index.html")
    return p.replace(os.sep, "/")


def meta(src, pattern):
    m = re.search(pattern, src, re.I | re.S)
    return html.unescape(m.group(1)) if m else ""


def inbound(path):
    """Indexierbare Seiten (außer der Seite selbst), die auf path verlinken."""
    name = os.path.basename(path)
    hits = []
    for other in glob.glob("**/*.html", recursive=True):
        other = other.replace(os.sep, "/")
        if other == path or other.startswith(("node_modules/", ".")):
            continue
        src = read(other)
        if not src or name not in src or blocked(src):
            continue
        if any(resolve(h, other) == path for h in HREF.findall(src)):
            hits.append(other)
    return hits


def check(path):
    err, warn = [], []
    src = read(path)
    if src is None:
        return [f"Datei nicht lesbar"], warn
    if blocked(src):
        return err, warn  # noindex/Redirect: nicht Gegenstand dieser Prüfung
    text = visible(src)
    low = text.lower()

    # 1) eingehende Links
    links_in = inbound(path)
    if ARCHIVE not in links_in:
        err.append(f"Regel 6: kein Eintrag im Archiv {ARCHIVE}")
    if not [p for p in links_in if p != ARCHIVE]:
        err.append("Regel 6: verwaist — keine andere indexierbare Seite (Hub/verwandter "
                   "Artikel) verlinkt den Artikel")

    # 2) ausgehende interne Links
    bad = set()
    external = set()
    for h in HREF.findall(src):
        t = resolve(h, path)
        if t is None:
            if h.startswith("http") and not NOT_SOURCE.search(h):
                external.add(h)
            continue
        tsrc = read(t) if t.endswith((".html", ".htm")) else None
        if tsrc and blocked(tsrc) and t not in PFLICHT_NOINDEX:
            bad.add("/" + t)
    for t in sorted(bad):
        if t.lstrip("/") in NOINDEX_OK:
            warn.append(f"Regel 6: Link auf bewusst noindex gestellte Seite {t} (Ausnahme laut article-gate-noindex-ok.txt)")
        else:
            err.append(f"Regel 6: interner Link auf noindex-/Redirect-Seite {t}")

    # 3) Quellen
    if KPI.search(text) and not external:
        err.append("Regel 5: Kennzahlen im Text, aber keine externe Quelle verlinkt")

    # 4) Zahlen in Title/Meta müssen im Text stehen
    body_nums = nums(text)
    title = meta(src, r"<title>(.*?)</title>")
    heads = {
        "title": title,
        "description": meta(src, r'<meta[^>]+name=["\']description["\'][^>]+content="([^"]*)"'),
        "og:description": meta(src, r'<meta[^>]+property=["\']og:description["\'][^>]+content="([^"]*)"'),
        "twitter:description": meta(src, r'<meta[^>]+name=["\']twitter:description["\'][^>]+content="([^"]*)"'),
    }
    for key, val in heads.items():
        missing = sorted(nums(val) - body_nums)
        if missing:
            err.append(f"Regel 2: Zahl(en) {', '.join(missing)} in <{key}> stehen nicht im Artikeltext")
    if len(title) > 60:
        warn.append(f"Regel 7: Title hat {len(title)} Zeichen (> 60)")

    # 5) FAQ aus dem Artikeltext
    for block in JSONLD.findall(src):
        try:
            data = json.loads(block)
        except ValueError:
            continue  # ungültiges JSON-LD meldet validate-changed.py
        nodes = data.get("@graph", [data]) if isinstance(data, dict) else data
        for node in nodes:
            if not isinstance(node, dict) or node.get("@type") != "FAQPage":
                continue
            for q in node.get("mainEntity", []):
                name = re.sub(r"\s+", " ", html.unescape(q.get("name", ""))).strip()
                ans = html.unescape(q.get("acceptedAnswer", {}).get("text", ""))
                if name.lower() not in low:
                    err.append(f"Regel 3: FAQ-Frage nur im JSON-LD, nicht sichtbar: „{name[:70]}“")
                missing = sorted(nums(re.sub(r"<[^>]+>", " ", ans)) - body_nums)
                if missing:
                    err.append(f"Regel 3: FAQ-Antwort zu „{name[:50]}“ nennt Zahl(en) "
                               f"{', '.join(missing)}, die nicht im Artikel stehen")

    # 6) Prozess-Spuren
    m = TRACES.search(text)
    if m:
        err.append(f"Regel 4: Prozess-Spur im Text: „{m.group(0)}“")

    # 7) Regel 11: eigener Inhalt, keine Prüfdaten im Quelltext
    if "translation-of-de-site" in src:
        err.append("Regel 11: Seite ist als Übersetzung der deutschen Seite markiert")
    if re.search(r'["\']?(?:factcheck_ledger|qa_score|checker)["\']?\s*:', src):
        err.append("Regel 4: Prüfdaten (QA/Faktencheck) stehen im HTML")

    # 8) Prüf-Sidecar widerspricht sich
    side = read(path + ".qa.json")
    if side:
        try:
            qa = json.loads(side)
            if qa.get("factcheck") == "pass" and qa.get("factcheck_ledger", {}).get("checked") is False:
                warn.append("Sidecar .qa.json: factcheck=pass, aber Ledger checked=false — "
                            "Zahlen sind NICHT gegen das Original belegt")
        except ValueError:
            warn.append("Sidecar .qa.json ist kein gültiges JSON")
    return err, warn


def main(argv):
    lenient = "--lenient" in argv
    files = [a for a in argv if not a.startswith("--")]
    files = [f.replace(os.sep, "/") for f in files
             if re.fullmatch(r"blog/[^/]+\.html", f.replace(os.sep, "/")) and os.path.isfile(f)]
    if not files:
        print("article-gate: keine Blog-Artikel zu prüfen.")
        return 0
    failed = 0
    for f in files:
        err, warn = check(f)
        if lenient:
            warn, err = err + warn, []
        for w in warn:
            print(f"::warning file={f}::{w}")
        for e in err:
            print(f"::error file={f}::{e}")
        print(f"{'✗' if err else '✓'} {f}: {len(err)} Verstoß/Verstöße, {len(warn)} Warnung(en)")
        failed += bool(err)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
