# CLAUDE.md — MB Capital Strategies Global (EN)

Englische Schwesterseite von mbcapitalstrategies.com. Ausführliche Projektdoku: `CLAUDE.md` im DE-Repo (MPB190799/Mbcapitalstrategies). Viele übersetzte Seiten sind bewusst `noindex` (Entscheidung Nov. 2026) — nicht wieder in Menüs, Listen oder Sitemaps aufnehmen. Diese Datei liegt in `.claude/` und wird nicht veröffentlicht.

## ⚠️ Regeln für die Flotte (PFLICHT für alle Agenten & Skripte)

Gilt für jeden, der Inhalte erzeugt oder ändert: `artikel-auto.py`, SEO-/GEO-/CRO-Agenten,
`ctr-titel-schritt.py`, `webseite-*.py`, Claude-Sitzungen. Eingeführt 02.12.2026 nach einem
Content-Audit (falsche Firmennamen aus Transkripten, widersprüchliche Renditen, 162 Artikel ohne
Quelle, 32 verwaiste Artikel). Die Flotte pusht direkt auf `main` — die PR-Prüfung greift dort
nicht. Deshalb gelten diese Regeln VOR jedem Push.

**1. Firmennamen exakt.** Offizielle Schreibweise verwenden (FLEX LNG, Wallenius Wilhelmsen,
Medical Properties Trust, Main Street Capital, Höegh Autoliners, CMB.Tech …). Transkripte enthalten
Hörfehler („Flex Energy“, „Valenius“) — jeden Namen gegen die Unternehmensseite prüfen.
Neuen Fehler gefunden → in `.claude/scripts/fix-names.py` (`FIXES`) ergänzen.

**2. Zahlen müssen überall gleich sein.** Title, H1, Meta-Description, og/twitter, JSON-LD und FAQ
dürfen nur Zahlen nennen, die im Artikel selbst (Text/Tabelle) stehen — mit demselben Wert.
Jede Kennzahl (Rendite, Kurs, Dividende) braucht ein Stand-Datum. Rendite ≠ Yield-on-Cost:
immer dazuschreiben, welche gemeint ist. Kann eine Zahl nicht aktuell belegt werden → aus
Title/H1/Meta weglassen statt raten.

**3. FAQ nur aus dem Artikeltext.** Jede FAQ-Antwort muss sich wörtlich auf eine Aussage im
Artikel stützen (Negativbeispiel: Ex-Tag von Dorian LPG wurde FLEX LNG zugeschrieben).

**4. Keine Prozess-Spuren im Text.** Nie „Transkript“, „Hier sind die Fakten aus …“, „laut
Videopaket“, Platzhalter oder Prompt-Reste veröffentlichen.

**5. Quellen verlinken.** Behauptungen mit Quelle („laut CNBC“, „FAKT (EIA …)“) möglichst mit
Link zur Primärquelle (Geschäftsbericht, IR-Seite, Behörde). Die Box „Sources & primary data“
ergänzt `add-sources.py` automatisch — neue Unternehmen: IR-URL im Browser prüfen und in
`.claude/scripts/sources.json` eintragen. Nie ungeprüfte oder erfundene URLs.

**6. Keine verwaisten Seiten.** Jeder neue Artikel braucht interne Links (Archiv, passender
Hub, 2–3 verwandte Artikel). Interne Links nie auf `noindex`- oder Redirect-Seiten setzen.

**7. Erst prüfen, dann neu schreiben (Kannibalisierung).** Vor einem neuen Artikel prüfen, ob es
schon eine Seite mit derselben Suchabsicht gibt → bestehende Seite erweitern statt neue anlegen.
Titel ≤ 60 Zeichen und eindeutig.

**8. Design nicht anfassen.** Keine eigenen Navigationen, Inline-Designs oder Design-Skripte
einbauen; das Design kommt zentral aus dem Designsystem. `apply-glow.py` nicht ausführen.

**9. Google-Grundsätze (offiziell, geprüft 02.12.2026).** Vertrauen (E-E-A-T) zählt bei Finanzthemen
am meisten; massenhaft erzeugte Seiten ohne Mehrwert gelten als Spam („scaled content abuse“);
KI-Texte vor Veröffentlichung manuell faktenprüfen; keine Seiten pro Suchvariante. FAQ-Rich-Results
gibt es seit 07.05.2026 nicht mehr, `llms.txt` ignoriert Google — beides ist kein Ranking-Hebel.

**10. Pflicht vor jedem Push eines neuen Artikels (seit 20.12.2026):**
`python3 .github/scripts/article-gate.py blog/<neu>.html` muss mit Exit 0 enden — sonst NICHT pushen.
Prüft mechanisch Regeln 2–7: Archiv-Eintrag in `pages/blog.html` + mind. ein weiterer eingehender Link,
keine Links auf `noindex`-/Redirect-Seiten, externe Quelle bei Kennzahlen, Zahlen in Title/Meta = Text,
FAQ sichtbar und aus dem Text, keine Prozess-Spuren. Anlass: VLCC-Artikel vom 20.12. ging mit 10 Verstößen
live, obwohl das Sidecar „14/14 PASS“ meldete. Ein Sidecar mit `factcheck: pass` und Ledger
`checked: false` ist KEIN Beleg — Zahlen gegen die Originalquelle prüfen und diese verlinken.
Fachlich: Reederei nur als Profiteur einer Rate nennen, wenn sie die Schiffsklasse auch betreibt
(TORM und Scorpio Tankers = Produktentanker, keine VLCCs). `.github/workflows/article-gate.yml` meldet
Verstöße nach direkten Pushes auf `main` (rot), kann den Push aber nicht verhindern.

**11. Nur eigener englischer Inhalt (seit 28.12.2026).** Google zählt maschinell übersetzte Seiten ohne Mehrwert zu „scaled content abuse“. Deshalb:
keine Übersetzung oder Umformulierung deutscher Artikel mehr veröffentlichen. Jeder Artikel braucht etwas, das es auf
der deutschen Seite nicht gibt (eigene Depotdaten, Steuer- oder Handelsfrage internationaler Anleger, eigene Rechnung
mit verlinkter Primärquelle). Die am 28.12.2026 entfernten Übersetzungen, Einzelglossarseiten und Weiterleitungen
nicht wiederherstellen, nicht auf `index` setzen und nicht in Menüs, Listen, `llms.txt` oder Sitemaps aufnehmen.
Neue Begriffe kommen in `pages/glossary.html`, nicht auf eigene Seiten. Leitzins, Gold- und Ölpreis nur mit Datum und
Link zur Primärquelle nennen (Fehler bis 28.12.: „Fed senkt“ und „Gold über $6,280“, beides falsch).

**12. Depotzahlen nur aus Trade Republic und Scalable Capital (seit 28.12.2026).** Alle Depotwerte, Gewichte, Renditen und
Dividenden auf der englischen Seite beziehen sich ausschließlich auf diese beiden Konten (Parqet, mit Stand-Datum). Zahlen aus
Auswertungen mit einem anderen Kontenumfang, auch von der deutschen Seite, nicht übernehmen.

**Automatisch abgesichert (läuft vor jedem Deploy, `.claude/scripts/post-publish.sh`):**
`fix-names.py` → `add-sources.py` (EN-Seite: über `.github/workflows/post-publish.yml`, das Ergebnis wird zurück-committet). Das ersetzt die Regeln oben NICHT,
sondern fängt nur bekannte Fehler ab.


## Lokale Vorschau ohne Werbung und Analytics (seit 30.12.2026)

Lokale Kopien (127.0.0.1, localhost, file://) laden sonst den AdSense-Code und zählen als Seitenaufrufe im Konto
(29.12.2026: 277 von 325 Aufrufen, alle aus lokalen Vorschauen, 0 € Einnahmen). Deshalb bei jeder lokalen Vorschau,
jedem Screenshot und jedem Browser-Test die Werbe- und Analytics-Hosts sperren:

- Playwright: `await context.route(/(googlesyndication|googletagmanager|google-analytics|doubleclick|googleadservices)\./, r => r.abort());`
- Chromium/Chrome: `--host-resolver-rules="MAP pagead2.googlesyndication.com 0.0.0.0, MAP www.googletagmanager.com 0.0.0.0, MAP *.google-analytics.com 0.0.0.0"`

Die Flotte zählt in Cockpit und Auswertungen ohnehin nur die echte Domain (Filter `DOMAIN_NAME=@mbcapitalstrategies`).
