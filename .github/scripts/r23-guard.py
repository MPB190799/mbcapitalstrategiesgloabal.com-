#!/usr/bin/env python3
"""r23-guard — Pre-Push-Wächter gegen R23-Earnings-Detail-Lecks.

Hintergrund: knowledge/earnings-gating-policy.md (Marco 05.06.2026). Quartalsbericht-DETAIL
ist ein bezahltes Produkt (Premium-Newsletter). Auf kostenlosen/öffentlichen Kanälen darf nur
die SCHLAGZEILE stehen (Dividende: Betrag/Ex-Tag/Erhöhung-Kürzung + qualitatives "hat die
Erwartungen geschlagen", OHNE Zahlen). Am 17.06.2026 leckten 8 Blog-Seiten Q1-Detail an
content-qa STUFE 3d vorbei → dieser Guard verhindert die Wiederholung an der Wurzel.

Regel: eine blog/*.html-Seite, die Quartals-DETAIL-Marker trägt (EPS/Guidance/EBITDA/Consensus/
Nettogewinn-Payout/KGV+Zahl) UND NICHT `noindex` ist = R23-Verstoß. Exit 1 (blockt Push/Commit).
- `noindex` (gated/embargo) → ok, durchgelassen.
- Sample-Ausnahme FRO/NEM (project_r23-sample-exception) → durchgelassen.
- Reine Dividenden-Headline ohne Detail-Marker → ok.
- Dividenden-Guidance (Ausschüttungs-/dividend-Guidance bestätigt/raised) → explizit FREI per R23.
- Beat/Miss ja-nein ohne begleitende Zahl → explizit FREI per R23 ("Beat/Miss ja-nein" = Schlagzeile).

KALIBRIERUNG 20.07.2026 (false-positive-fix nach Audit):
  - "Guidance-Änderung"-Pattern schoss auf Dividenden-Guidance ("Ausschüttungs-Guidance bestätigt")
    → unzulässig, Dividenden-Guidance ist laut CLAUDE.md R23 explizit frei. Fix: Guidance-Pattern
    jetzt auf NICHT-Dividenden-Kontext beschränkt (negative lookahead auf Ausschüttungs/divid/dividend).
  - "Beat/Miss vs. Konsens" allein (ohne begleitende Reporting-Zahl) war zu sensitiv →
    wird jetzt als SCHWACHER Marker behandelt (THRESHOLD auf 2 bei reinen Weich-Markern).
  Der neue THRESHOLD=2 gilt nur für Weich-Marker (Beat/Miss-allein + Guidance-allein); für
  Hard-Marker (EPS mit Zahl, Konsens-Zahl, Q-Umsatz/-Gewinn) bleibt ein einziger Treffer
  ausreichend. Implementierung: Hard- vs. Soft-Marker unterschieden.

EN-SCHIENE NACHGERUESTET 15.08.2026 (content-qa-Fund, Eskalation 2026-08-15-171117):
  Der Guard war auf der gesamten EN-Schiene blind UND meldete dabei PASS — die gefaehrlichste
  Kombination, weil ein "r23-guard PASS" als Beleg protokolliert wurde (eigener Lauf 07.08.).
  Vier reproduzierte Defekte, alle gefixt:
   (1) Ein POSITIONALES Dateiargument wurde ignoriert. `r23-guard.py datei.html` scannte
       stattdessen die Standard-Repos und meldete "425 Blog-Seiten gescannt · 0 VERSTOESSE" —
       ein PASS ueber eine Datei, die nie angefasst wurde. Jetzt: positionale Pfade = --files.
   (2) `--files` liess alles durch, was nicht auf .html endet (`.md`-Entwuerfe fuer Medium/
       Reddit/EN-Blog) — Ausgabe "0 Blog-Seite(n) geprueft", Exit 0. Jetzt: .md/.txt/.markdown
       werden mitgeprueft, und ein nicht pruefbares Argument ist ein FEHLER (Exit 2), kein PASS.
   (3) Nicht existente Pfade ergaben still Exit 0. Jetzt Exit 2.
   (4) Die Muster waren faktisch deutschsprachig. Ein vollstaendiger englischer Full-Audit
       (reported revenue HK$13.938m, NPI-Marge, net debt/EBITDA 5,6x, payout 100 %,
       coverage 1,01x, FY26/27-Guidance) erzeugte NULL Treffer. Jetzt eigene EN-Schiene:
       Report-KONTEXT (H1/FY/interim/quarterly results, "reported ...") UND mindestens eine
       gemeldete Report-ZAHL. Der Kontext-Zwang ist Absicht — ohne ihn wuerde jede
       Bewertungs-These mit "payout ratio 60 %" mitflaggen, und ein Gate, das staendig
       falsch blockt, wird umgangen statt erfuellt.
  Beweis (beide Richtungen): scripts/tests/guard-fixtures-test.sh §R23, taeglich in daily-guards.sh.

Einsatz:
  python3 scripts/r23-guard.py                      # scannt Standard-Repos, Report
  python3 scripts/r23-guard.py --repo /pfad ...     # eigene Pfade
  python3 scripts/r23-guard.py datei.html ...       # genau diese Datei(en) (= --files)
  python3 scripts/r23-guard.py --strict             # Sweep: Exit 1 bei Verstoß (für git pre-push-Hook)
Exit-Codes: 0 = sauber · 1 = Verstoß · 2 = nicht pruefbar (Datei fehlt/unbekannter Typ) —
  Exit 2 ist ausdruecklich KEIN PASS. Artefakt-Modus (Datei-Argumente/--files): ein gefundenes
  Leck beendet IMMER mit 1, auch ohne --strict (16.08.2026 — qa-selfcert-recheck.py ruft ohne
  --strict auf und urteilt am Exit-Code). Bestands-Sweep (--repo): meldet Lecks, beendet aber
  nur mit --strict ungleich 0 — der bekannte Altbestand darf nicht jeden Lauf blocken.
Als pre-push-Hook (im Website-Repo .git/hooks/pre-push):
  python3 /home/mbcap/mb-evolution/scripts/r23-guard.py --repo "$PWD" --strict || exit 1
"""
import datetime
import hashlib
import json
import os
import re
import sys
import glob

DEFAULT_REPOS = [
    "/home/mbcap/websites/DE-Seite",
    "/home/mbcap/websites/EN-Seite",
]

# Sample-Ausnahme: 2 bewusst öffentliche Demo-Earnings-Seiten (Marco 10.06., project_r23-sample-exception)
SAMPLE_EXCEPT = ("fro", "frontline", "nem", "newmont")  # Slug-Teile, die NICHT geflaggt werden

# KERN-UNTERSCHEIDUNG (Kalibrierung 17.06.2026, nachgeschärft 20.07.2026): R23 verbietet
# QUARTALSBERICHT-REPORTING (konkrete Q-Ergebnisse: gemeldetes EPS, Beat/Miss vs. Konsens MIT
# Zahl, Guidance-Änderung mit konkretem Ziel, gemeldeter Quartalsumsatz/-gewinn) — NICHT:
# - generisches Bewertungs-Vokabular (EBITDA/KGV/P/E in Valuation-These)
# - Dividenden-Guidance (Ausschüttungs-/dividend-Guidance = explizit frei per CLAUDE.md R23)
# - Beat/Miss ja-nein ALLEIN ohne Zahl (= Schlagzeile, explizit frei per CLAUDE.md R23)
#
# HARD-MARKER (ein Treffer allein = Verstoß): EPS mit Zahl, Konsens-Schätzung mit Zahl,
#   Q-Umsatz/-Gewinn mit Zahl, Quartalsbericht + Zahl.
# SOFT-MARKER (zwei Treffer nötig = Verstoß, damit Kombi-Signal nötig): Beat/Miss-allein,
#   Guidance-Änderung-allein (ohne Zahl, ohne Dividenden-Kontext).
# JSE-SCHIENE (16.08.2026, content-qa-Selbstfund, Eskalation 2026-08-16-044721):
# HEPS ("headline earnings per share") ist die PFLICHT-Ergebniskennzahl jedes JSE-Emittenten
# (JSE Listings Requirements 8.63) — suedafrikanische Titel melden HEPS, nicht EPS. Das Muster
# \bEPS\b greift in "HEPS" NICHT, weil H und E beide Wortzeichen sind und die Wortgrenze damit
# faellt. Der Waechter war auf der ganzen SA-Schiene blind (Thungela, Sasol, Exxaro) und meldete
# dabei PASS. \bH?EPS\b deckt beide Schreibweisen ab.
#
# Zweiter Teil desselben Funds: die Waehrungsklasse [$€£] kennt kein blankes "R" (Rand). Eine
# Rand-Zahl ist fuer einen JSE-Emittenten der Normalfall, nicht die Ausnahme. Die Wortgrenze vor
# dem R ist dabei nicht Kosmetik, sondern der ganze False-Positive-Schutz: sie verhindert Treffer
# in "EUR 5" und "ZAR 5" (R jeweils von einem Wortzeichen gefolgt-vorangestellt) und verlangt
# eine unmittelbar folgende Ziffer — das deutsche Wort "Rand"/"Randlage" kann damit nie zuenden.
_R = r"(?:[$€£]|\bR(?=\s?\d))"
HARD_PATTERNS = [
    # gemeldetes EPS/HEPS mit Zahl ("EPS $1,21", "HEPS von R21,40", "1,21 EPS", "Gewinn je Aktie $1,21")
    (rf"\bH?EPS\b[^.\n]{{0,25}}{_R}?\s?\d", "gemeldetes EPS/HEPS (Zahl)"),
    (r"\d[^.\n]{0,15}\bH?EPS\b", "gemeldetes EPS/HEPS (Zahl)"),
    (rf"(Gewinn je Aktie|earnings per share|headline earnings(?: per share)?)[^.\n]{{0,25}}{_R}?\s?\d",
     "gemeldetes EPS/HEPS (Zahl)"),
    # Konsens-Schätzung MIT Zahl (ohne Zahl = Schlagzeile = frei)
    (rf"(consensus|konsens|analyst)[^.\n]{{0,20}}(estimat|schätzung|erwartung)[^.\n]{{0,25}}{_R}?\s?\d", "Konsens-Schätzung (Zahl)"),
    # Guidance MIT konkreter Zahl (ohne Zahl = direktionale Headline = frei)
    # Dividenden-Guidance-Ausnahme wird durch den DIVIDEND_GUIDANCE_EXCLUSION-Check im scan_file
    # auf Satzebene behandelt (kein variabel-breiter Lookbehind nötig).
    (r"(angehoben|gesenkt|raised|cut|lowered|erhöht)[^.\n]{0,30}(guidance|ausblick|prognose|EBITDA|TCE|umsatz|revenue)[^.\n]{0,20}[$€£]?\s?\d", "Guidance-Zahl (konkret)"),
    # konkreter Quartalsbericht-Kontext + gemeldete Top/Bottom-Line-Zahl
    (rf"Q[1-4][\s’’/-]?(?:20)?2[0-9][^.\n]{{0,50}}(umsatz|revenue|nettogewinn|net income|net profit)[^.\n]{{0,15}}{_R}?\s?\d", "Q-Umsatz/-Gewinn gemeldet"),
    (rf"(Quartalszahlen|Quartalsbericht|quarterly results|quarterly earnings|Q[1-4]-(?:Ergebnis|Zahlen))[^.\n]{{0,50}}{_R}\s?\d", "Quartalsbericht + Zahl"),
    # Deutsche H1-/Halbjahres-/Geschaeftsjahr-Schiene (07.09.2026, content-qa-Fund,
    # Eskalation 2026-09-06-184921): die Q-Muster verlangen Q[1-4]-Kontext — der identische
    # Audit-Satz mit "erstes Halbjahr 2026" statt "Q2 2026" lief exit 0 durch den
    # agentenlosen Waechter (bewiesen 06.09. im Live-Test: /tmp/r23test/fall10 vs fall11).
    # ENOG.L + GRT.JO melden H1 am 09.09. — genau dann produzieren deutsche Gratis-Kanaele
    # H1-Content. Die EN-Schiene deckt H1/FY via _PERIOD bereits ab; hier das deutsche
    # Gegenstueck. Dividendenbeträge bleiben bewusst draussen (R23: Dividenden-Headline frei),
    # Kennzahlen-Woerter identisch mit dem Q-Muster darueber — keine neue Streuung.
    (rf"(?:H[12][\s’’/-]?(?:20)?2\d|halb\s?jahr\w*|"
     rf"(?:erstes|zweites|ersten|zweiten|1\.|2\.)\s+halbjahr|"
     r"Gesch(?:ä|ae)ftsjahr\w*|Jahresergebnis|Jahresüberschuss|Gesamtjahr|"
     rf"FY[\s’’/-]?(?:20)?2\d)"
     rf"[^.\n]{{0,60}}(umsatz|revenue|nettogewinn|net income|net profit|jahresüberschuss)"
     rf"[^.\n]{{0,25}}{_R}?\s?\d", "H1-/FY-Umsatz/-Gewinn gemeldet"),
    # Spiegelvariante (deutsche Wortstellung Zahl-vor-Periode): "Umsatz von 1,2 Mrd USD im
    # ersten Halbjahr" — Perioden-Nachtrag im selben Satz, sonst waere die Satzstellung eine
    # einfache Umgehung des Musters darueber. Die Lücke nach der Zahl toleriert die Abkür-
    # zungspunkte von Mrd./Mio./Mill. als NICHT-Satzgrenze (gemessener False-Negative-Fall
    # in der Fixture: "1,2 Mrd. USD im ersten Halbjahr" scheiterte an [^.\n]) — echte Satz-
    # grenzen (Punkt + Grossbuchstabe) blocken die Lücke weiterhin.
    (rf"(umsatz|revenue|nettogewinn|net income|net profit|jahresüberschuss)[^.\n]{{0,25}}{_R}?\s?\d"
     rf"(?:[^.\n]|(?:Mrd|Mio|Mill|Mr|ca|bzw)\.){{0,40}}"
     rf"(?:im\s+)?(?:H[12][\s’’/-]?(?:20)?2\d|halb\s?jahr\w*|Gesch(?:ä|ae)ftsjahr\w*|"
     r"FY[\s’’/-]?(?:20)?2\d)", "H1-/FY-Umsatz/-Gewinn gemeldet (Periode nachgestellt)"),
]
# Soft-Marker: Beat/Miss allein ODER Guidance-Richtung allein (ohne Zahl, ohne Dividenden-Kontext).
# Per CLAUDE.md R23 sind diese Signale — auch in Kombination — explizit als FREI gelistet:
# "Beat/Miss ja-nein, 'Ausblick angehoben', 'Rekordumsatz', Dividende bestätigt" = free tier.
# Die R23-Grenze ist die konkrete gemeldete Report-Zahl (Hard-Marker), NICHT die Kombination
# mehrerer qualitativer/direktionaler Signale. Daher: Soft-Marker allein (egal wie viele)
# = KEIN Verstoß. Nur Hard-Marker erzeugen einen Verstoß.
# Soft-Marker werden dennoch erfasst und gemeldet (als Hinweis / informationell), aber nicht
# als eigenständige Violation gewertet.
SOFT_PATTERNS = [
    # Beat/Miss ja-nein ohne Zahl (= Headline, frei per R23)
    (r"(beat|miss(?:ed)?|übertr(?:af|offen)|verfehl|schlug|toppte)[^.\n]{0,35}(consensus|konsens|erwartung|estimat|schätzung|analyst)", "Beat/Miss-Headline (ohne Zahl)"),
    # Guidance-Richtung ohne Zahl, NICHT Dividenden-Kontext
    # Negativ-Lookahead auf Dividenden-Kontext im selben Satz ist in Python-re schwierig bei variablem
    # Abstand, daher: Guidance-Pattern + expliziter Filter auf Dividenden-Marker danach.
    (r"(?:guidance|ausblick|prognose|jahresziel)[^.\n]{0,45}(?:angehoben|anheben|gesenkt|senken|raised|cut|lowered|erhöht|reduziert|bestätigt)", "Guidance-Richtung (ohne Zahl)"),
]
# Dividenden-Kontext: wenn diese Wörter im selben Satz (max 60 Zeichen) vor dem Guidance-Match
# stehen, ist es Dividenden-Guidance → Soft-Marker wird ignoriert.

# ── EN-SCHIENE (15.08.2026) ─────────────────────────────────────────────────────
# Zweistufig statt einstufig: KONTEXT (stammt der Text aus einer Ergebnisveroeffentlichung?)
# UND ZAHL (nennt er eine gemeldete Report-Zahl?). Erst beides zusammen ist ein R23-Leck.
#
# Warum nicht einfach die deutschen Muster um englische Woerter erweitern: die deutschen
# Hard-Marker tragen ihren Kontext im Muster selbst ("Quartalsbericht + Zahl"). Im Englischen
# steht die Kennzahl viel haeufiger isoliert in einer Bewertungs-These ("payout ratio of 60%",
# "trades at 6x EBITDA") — die ist per R23 frei. Ohne Kontext-Zwang haette dieser Guard den
# halben EN-Blog-Bestand geflaggt und waere binnen einer Woche abgeschaltet worden.
# Waehrungen bewusst breit inkl. ISO-Codes: der Fund-Fall war HK$/HKD — ein Muster, das nur
# $/€/£ kennt, ist auf jedem asiatischen oder skandinavischen Titel blind.
# Bare "R" (Rand) steht BEWUSST am Ende der Alternation: R$ (Real) und die ISO-Codes muessen
# zuerst greifen. Der Lookahead auf die Ziffer haelt "EUR"/"ZAR" und das deutsche Wort "Rand"
# draussen — siehe Begruendung bei _R oben (JSE-Fund 16.08.2026).
_CUR = (r"(?:HK\$|US\$|S\$|A\$|C\$|R\$|\$|€|£|¥|HKD|USD|EUR|GBP|NOK|SEK|DKK|ZAR|CNY|SGD|JPY|"
        r"CHF|AUD|CAD|\bR(?=\s?\d))")
_NUM = rf"(?:{_CUR}\s?\d|\d[\d.,]*\s?(?:m\b|bn\b|mn\b|million|billion|%|cents?\b|x\b))"
# HEPS/headline earnings ausdruecklich VOR EPS: die JSE-Pflichtkennzahl soll als solche im
# Befund stehen und nicht nur zufaellig als Teilzeichenkette von "EPS" mitmatchen.
_METRIC = (r"(?:revenue|turnover|net income|net profit|net loss|net property income|NPI|EBITDA|"
           r"headline earnings(?: per share)?|HEPS|EPS|earnings per share|distributable income|"
           r"DPU|FFO|AFFO|operating profit|operating income)")
_VERB = (r"(?:reported|posted|announced|delivered|recorded|booked|came in at|stood at|"
         r"rose (?:to|from)|fell (?:to|from)|increased to|declined to|totall?ed)")
_PERIOD = (r"(?:Q[1-4]\s?(?:FY)?\s?(?:20)?2\d|H[12]\s?(?:FY)?\s?(?:20)?2\d|FY\s?(?:20)?2\d|"
           r"first half|second half|the quarter|the half[- ]year|the period|full[- ]year)")

# WICHTIG — SATZWEITE STATT DOKUMENTWEITE (Kalibrierung 15.08.2026, vor dem Ausrollen gemessen):
# Der erste Entwurf verband "Report-Kontext irgendwo im Dokument" mit "Report-Zahl irgendwo im
# Dokument". Gegen den Live-Bestand gemessen: 38 Treffer, davon der Grossteil FALSCH — der
# Kontext kam aus der QUELLENANGABE am Seitenende ("Sources: Realty Income IR Q1 2026 Earnings
# Release"), die Zahl aus einem voellig anderen Absatz ("AFFO payout ratio of ~75%" als
# Ausschuettungs-POLITIK, per R23 frei). Ein Gate mit dieser Trefferquote wird abgeschaltet,
# nicht befolgt. Deshalb muessen Kontext und Zahl im SELBEN SATZ stehen ([^.\n] kreuzt keinen
# Satzpunkt) — genauso, wie die deutschen Hard-Marker es seit jeher halten.
EN_HARD_PATTERNS = [
    (rf"{_VERB}[^.\n]{{0,45}}{_METRIC}[^.\n]{{0,40}}{_NUM}", "EN: gemeldete Report-Zahl (Verb+Kennzahl+Zahl)"),
    (rf"{_METRIC}[^.\n]{{0,25}}{_NUM}[^.\n]{{0,40}}{_PERIOD}", "EN: Kennzahl+Zahl fuer Berichtsperiode"),
    (rf"{_PERIOD}[^.\n]{{0,60}}{_METRIC}[^.\n]{{0,30}}{_NUM}", "EN: Berichtsperiode+Kennzahl+Zahl"),
    (rf"net[- ]debt\s*(?:to|/)\s*EBITDA[^.\n]{{0,35}}"
     rf"(?:{_VERB}|widened|improved|deteriorated)[^.\n]{{0,20}}\d[\d.,]*\s?x",
     "EN: Leverage-Entwicklung gemeldet (Net Debt/EBITDA)"),
    (rf"(?:{_VERB}|{_PERIOD})[^.\n]{{0,60}}(?:payout ratio|distribution ratio|"
     rf"(?:dividend|distribution|cash|interest) cover(?:age)?)[^.\n]{{0,25}}\d",
     "EN: Payout/Coverage aus dem Bericht"),
    (rf"(?:payout ratio|distribution ratio|(?:dividend|distribution|cash) cover(?:age)?)"
     rf"[^.\n]{{0,25}}{_NUM}[^.\n]{{0,40}}{_PERIOD}", "EN: Payout/Coverage fuer Berichtsperiode"),
    # Guidance braucht ein ENGLISCHES Verb. Das blosse Wort "Guidance" mit Zahl reicht nicht:
    # es ist im deutschen Analyse-Text ein Lehnwort ("Produktionsguidance 2026: 2,6 Mio Unzen")
    # und hat auf 6 deutschen Bestandsseiten fehlgezuendet. Die deutsche Guidance-Grenze regeln
    # die HARD_PATTERNS oben (Aenderungsverb + Zahl) — hier nur der englische Zwilling.
    # "outlook" allein bleibt draussen: "the outlook for tanker rates suggests 5% growth" ist
    # Marktmeinung und per R23 frei.
    (rf"(?:raised|cut|lowered|narrowed|reaffirmed|maintained|issued|updated)\s+"
     rf"(?:its\s+|the\s+|full[- ]year\s+|FY\s?(?:20)?2?\d*\s*)*guidance[^.\n]{{0,40}}{_NUM}",
     "EN: Guidance-Aenderung mit Zahl"),
    (rf"\bguid(?:ed|es|ing)\b[^.\n]{{0,45}}{_NUM}", "EN: Guidance mit Zahl"),
]

# AUSSCHUETTUNGS-POLITIK IST KEINE GEMELDETE ERGEBNISZAHL (16.08.2026, beim JSE-Fix gemessen).
# "The company targets distributing approximately 75% of adjusted HEPS" ist Thungelas
# Dividendenpolitik — per R23 ausdruecklich FREI ("Dividenden-Guidance ist frei"). Das Muster
# "\d ... HEPS" sieht darin aber eine Zahl neben einer Ergebniskennzahl und flaggte prompt zwei
# LIVE-Bestandsseiten (thungela-, yancoal-analysis-2026), die seit Monaten zu Recht offen sind.
# Unterscheidungsmerkmal: ein PROZENTSATZ *von* HEPS ist eine Quote (Politik), ein Betrag *als*
# HEPS ist das gemeldete Ergebnis. Ohne diese Ausnahme haette der HEPS-Fix zwei False Positives
# erzeugt — und ein Gate, das den erlaubten Normalfall blockt, wird umgangen statt befolgt.
PAYOUT_POLICY_EXCLUSION = re.compile(
    r"\d{1,3}\s?%\s*(?:of|des|der|vom)\s+(?:adjusted\s+|bereinigt\w*\s+)?H?EPS\b", re.I)

DIVIDEND_GUIDANCE_EXCLUSION = re.compile(
    r"(ausschüttungs|divid|dividend|distribution|ausschüttung|payout)[^.\n]{0,60}"
    r"(guidance|ausblick|prognose|jahresziel|bestätigt|confirmed|unchanged|unverändert)",
    re.I
)

# DIDAKTISCHES-BEISPIEL-AUSSCHLUSS (27.12.2026, code-pruefer-Fund, Auftrag a-20261226T200453Z):
# Das EPS-Muster matchte die Beispiel-Tabelle eines KGV-Lehrartikels ("Zyklus-Spitze vs.
# Zyklus-Boden", EPS (TTM) $3,50/$0,80, KGV 7,1/18,8) — fiktive Unterrichtswerte OHNE Emittent
# und OHNE Meldeperiode. R23 schuetzt GEMELDETE Emittentenzahlen, keine Rechenbeispiele.
# Zwei Bedingungen muessen BEIDE erfuellt sein, sonst kein Ausschluss (fail-closed):
#   (a) Dokument enthaelt UEBERHAUPT keine Meldeperiode (Q[1-4]/H1/H2/FY 20xx, Quartal,
#       Halbjahr, Geschaeftsjahr, quarterly, interim, Jahresergebnis) — ein echter
#       Quartals-/Halbjahres-Artikel hat Periodenkontext und bleibt hart geflaggt;
#   (b) ein Didaktik-Marker (Zyklus-Spitze/-Boden, fiktiv, hypothetisch, Beispielrechnung,
#       angenommen, Lehrbeispiel). Bare Jahreszahlen ("(2025)") zaehlen bewusst NICHT als
#       Periode — didaktische Spaltenkoepfe namen sonst den Ausschluss.
# Bewusst nur im "EPS"-Zweig wie PAYOUT_POLICY_EXCLUSION; die Q-/Quartalsbericht-/Guidance-
# Muster benoetigen Periodenkontext M im Muster selbst und treffen didaktische Tabellen dort
# nicht (gemessen am KGV-Artikel 27.12.: einziger Treffer war der EPS-Marker).
_PERIOD_MELDE_CTX = re.compile(
    r"\b(?:Q[1-4]|H[12]|FY)[\s’’/-]?(?:20)?2\d\b"
    r"|quartals?|quarter(?:ly)?|halb\s?jahr\w*|gesch(?:ä|ae)ftsjahr\w*"
    r"|interim|jahresergebnis|jahr(?:es)?ergebnis|quartalsergebnis",
    re.I,
)
DIDACTIC_EXCLUSION = re.compile(
    r"zyklus[- ]?(?:spitze|boden)|fiktiv\w*|hypothetisch\w*"
    r"|beispielrechnung|lehrbeispiel|angenommen[,;\s]",
    re.I,
)


def embargo_days():
    """Die Sperrfrist steht an EINER Stelle (knowledge/depot-earnings-radar.md §2a):
    scripts/newsletter-republish.py::EMBARGO_DAYS. Von dort lesen, nie abschreiben —
    eine an vier Orten kopierte Frist driftet, genau die Fehlerklasse vom 03.08.2026."""
    try:
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "newsletter-republish.py"), encoding="utf-8").read()
        m = re.search(r"^EMBARGO_DAYS\s*=\s*(\d+)", src, re.M)
        if m:
            return int(m.group(1))
    except Exception:
        pass
    # CI-Kopie (.github/scripts/ der Website-Repos, 02.12.2026): dort gibt es newsletter-republish.py nicht.
    # scripts/r23-guard-verteilen.sh schreibt den Wert daneben - gelesen aus derselben Quelle, nie abgeschrieben.
    try:
        t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "r23-embargo-tage.txt"), encoding="utf-8").read().strip()
        if t.isdigit():
            return int(t)
    except Exception:
        pass
    return None  # unbestimmbar -> fail-closed, siehe embargo_expired()


# ABGELAUFENE BERICHTSZEITRAEUME (02.12.2026, Claude/Marco "mach 1 und 2"):
# R23 sperrt Quartalsdetail fuer die Sperrfrist nach dem Versand - danach ist es frei. Der Waechter kannte
# kein Alter: der YouTube-Titel "Bayer Aktie: +19% EPS-Beat im Q1 2026?" (Q1-Zahlen vom Mai) blockte die
# automatisch erzeugte Videoseite dauerhaft, ohne dass jemand den Titel aendern kann. Jetzt: nennt der Satz
# um einen Treffer AUSDRUECKLICH Berichtszeitraeume (Q3 2026, H1 2026, FY 2025) und liegen ALLE davon mehr als
# PERIODE_FREI_TAGE nach ihrem Ende zurueck, ist der Treffer abgelaufen. 120 Tage = bis ~60 Tage Berichtsfrist
# + Sperrfrist + Puffer. Ohne Jahreszahl ("Q1 EPS 2,71") bleibt es ein Treffer (fail-closed).
PERIODE_FREI_TAGE = 120
_PERIODE_RX = re.compile(r"\b(?:(Q[1-4])|(H[12])|(FY))[\s’'/-]?((?:20)?2\d)\b", re.I)


def _periode_ende(art, jahr):
    import datetime
    j = int(jahr) if len(jahr) == 4 else 2000 + int(jahr)
    if art.upper().startswith("Q"):
        m = int(art[1]) * 3
    elif art.upper().startswith("H"):
        m = int(art[1]) * 6
    else:
        m = 12
    return datetime.date(j + (m // 12), (m % 12) + 1, 1) - datetime.timedelta(days=1)


def treffer_abgelaufen(text, start, ende):
    """True, wenn der Satz um den Treffer nur Berichtszeitraeume nennt, die laenger als PERIODE_FREI_TAGE vorbei sind."""
    import datetime
    links = max(text.rfind(".", 0, start), text.rfind("\n", 0, start), start - 120)
    rechts_kand = [i for i in (text.find(".", ende), text.find("\n", ende)) if i != -1]
    rechts = min(rechts_kand + [ende + 120])
    fenster = text[links + 1:rechts]
    perioden = _PERIODE_RX.findall(fenster)
    if not perioden:
        return False
    grenze = datetime.date.today() - datetime.timedelta(days=PERIODE_FREI_TAGE)
    try:
        return all(_periode_ende(q or h or fy, jahr) < grenze for q, h, fy, jahr in perioden)
    except ValueError:
        return False


def _hat_frischen_treffer(rx, text):
    return any(not treffer_abgelaufen(text, m.start(), m.end()) for m in re.finditer(rx, text, re.I))


def embargo_expired(html):
    """Latenz-Modell (CLAUDE.md R23, 03.08.2026): dieselbe Analyse darf oeffentlich laufen,
    sobald die Sperrfrist abgelaufen ist. Marker im Artefakt:
        <!-- r23-embargo-sent: 2026-07-01 -->
    Fail-closed: unlesbares Datum oder unbestimmbare Frist = NICHT abgelaufen. Ein Marker
    darf die Sperrfrist belegen, nie sie ersetzen."""
    m = re.search(r"<!--[^>]*\br23[-_ ]?embargo[-_ ]?sent\s*:\s*(\d{4}-\d{2}-\d{2})", html, re.I)
    if not m:
        return False
    days = embargo_days()
    if days is None:
        return False
    import datetime
    try:
        sent = datetime.date.fromisoformat(m.group(1))
    except ValueError:
        return False
    return datetime.date.today() >= sent + datetime.timedelta(days=days)


def has_noindex(html):
    return bool(re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', html, re.I))


def scan_file(path):
    try:
        html = open(path, encoding="utf-8", errors="replace").read()
    except Exception as e:
        return None
    base = os.path.basename(path).lower()
    if any(s in base for s in SAMPLE_EXCEPT):
        return ("sample", [])

    # Marco-Freigabe (nachgeruestet 27.07.2026 — vorher NUR Regeltext).
    # CLAUDE.md R23 sagt seit 10.07.2026 zu: "Freigabe-Marker im HTML <!-- r23-approved: marco -->
    # (oder r23-ok/r23-freigabe) -> r23-guard haelt sich komplett raus." Diese Logik existierte
    # NIRGENDS im Code — die einzige Ausnahme war der DATEINAME (SAMPLE_EXCEPT) plus noindex.
    # Folge: Marcos eigene, bewusst freigegebene Vollanalyse waere geflaggt worden, obwohl R23
    # ausdruecklich nur den Flotten-Autopiloten gaten soll, nicht Marco
    # ([[feedback_r23-gates-fleet-not-marco]]). Gefunden durch das neue guard-fixtures-test.sh.
    if re.search(r"<!--[^>]*\br23[-_ ]?(approved|ok|freigabe)\b", html, re.I):
        return ("approved", [])

    # Latenz-Modell (R23 seit 03.08.2026): abgelaufene Sperrfrist = dieselbe Analyse darf
    # oeffentlich laufen, nichts gekuerzt. VOR der Sperrfrist bleibt R23 unveraendert hart.
    if embargo_expired(html):
        return ("approved", [])

    # Trading-Statement-Freetier-Marker (nachgerüstet 14.08.2026, Gap blog-generator-subagent
    # 08.08.2026): eine 🔓-freie Handelsmitteilungs-Schlagzeile (z.B. "Thungela Trading Statement")
    # nennt oft dieselben Zahlenmuster wie ein 🔒-premium-pflichtiges Quartalsdetail (EPS/Guidance
    # mit Zahl) — der Regex kann Schlagzeile nicht von Detail unterscheiden, nur ein Agent kann das
    # bewusst beurteilen. Ein Agent, der die Handelsmitteilung als frei einordnet, setzt diesen
    # Marker EXPLIZIT statt eine wortspielerische Umformulierung zu suchen (die den Regex umgeht,
    # nicht das Gate selbst umsetzt — genau das gemeldete Symptom). Bewusst ENGER als r23-approved:
    # gilt nur für die HARD-Marker EPS/Guidance-Zahl, keine generelle R23-Aufhebung — ein
    # Quartalsbericht-Umsatz/-Gewinn-Treffer (Q-Ergebnis-Pattern) bleibt trotz Marker ein Verstoß.
    trading_statement_freetier = bool(
        re.search(r"<!--[^>]*\br23[-_ ]?freetier[-_ :]*trading[-_ ]?statement\b", html, re.I)
    )

    # Hard-Marker: ein einziger Treffer = Verstoß (enthält konkrete Zahl).
    # Ausnahme: "Guidance-Zahl (konkret)" trifft auf Dividenden-Guidance-Kontext → ignorieren.
    has_dividend_guidance_ctx = bool(DIVIDEND_GUIDANCE_EXCLUSION.search(html))
    # Tag-Strip vor allen Zahlenmuster-Scans (20.11.2026, Befund blog-generator-subagent):
    # Das Muster \d[^.\n]{0,15}\bH?EPS\b matchte "2>Die Grenzen: EPS" — die "2" stammt aus dem
    # <h2>-Tag, nicht aus einem Text. Jede H2, die frueh "EPS" enthaelt, blockte kraftlose den Push.
    # Muster laufen ab jetzt auf tag-gefreitem Body-Text; Marker-Checks (<!-- r23-approved --> etc.)
    # bleiben bewusst auf dem Roh-HTML (Kommentare sind selbst Tags).
    body_text = re.sub(r"<[^>]+>", " ", html)
    hard_hits = []
    for rx, label in HARD_PATTERNS:
        if _hat_frischen_treffer(rx, body_text):
            if "Guidance-Zahl" in label and has_dividend_guidance_ctx:
                # Nur flaggen wenn es Guidance-Zahl OHNE Dividenden-Kontext gibt.
                cleaned = DIVIDEND_GUIDANCE_EXCLUSION.sub("", body_text)
                if not _hat_frischen_treffer(rx, cleaned):
                    continue  # Nur Dividenden-Guidance → kein Hard-Hit
            if "EPS" in label:
                # Nur flaggen, wenn nach Abzug der Ausschuettungsquoten-Stellen noch ein
                # echter Ergebnis-Treffer uebrig bleibt (Politik != gemeldete Zahl).
                cleaned = PAYOUT_POLICY_EXCLUSION.sub(" ", body_text)
                if not _hat_frischen_treffer(rx, cleaned):
                    continue
                # Didaktisches Rechenbeispiel ohne Emittent/Periode ist kein R23-Detail
                # (27.12.2026, siehe DIDACTIC_EXCLUSION-Kommentar oben). Fail-closed:
                # irgendein Periodenkontext im Dokument oder fehlender Didaktik-Marker
                # hebt den Ausschluss wieder auf.
                if not _PERIOD_MELDE_CTX.search(body_text) and DIDACTIC_EXCLUSION.search(body_text):
                    continue
            if trading_statement_freetier and label in ("gemeldetes EPS/HEPS (Zahl)", "Guidance-Zahl (konkret)"):
                continue  # bewusst freigegebene Handelsmitteilungs-Schlagzeile, siehe Marker oben
            hard_hits.append(label)
    # EN-Schiene (15.08.2026): satzweite Kontext-Zahl-Kombination. Der Freetier-Marker fuer Handelsmitteilungen
    # gilt hier bewusst NICHT — er wurde fuer die deutsche Trading-Statement-Schlagzeile
    # eingefuehrt, nicht als Generalschluessel fuer einen englischen Voll-Audit.
    for rx, label in EN_HARD_PATTERNS:
        if _hat_frischen_treffer(rx, body_text):
            hard_hits.append(label)

    hard_hits = sorted(set(hard_hits))

    # Soft-Marker: Dividenden-Guidance-Kontext vorab ausfiltern, dann zählen.
    # has_dividend_guidance_ctx bereits oben gesetzt.
    soft_hits = []
    for rx, label in SOFT_PATTERNS:
        if re.search(rx, body_text, re.I):
            # Dividenden-Guidance filtern: wenn Soft-Marker "Guidance-Richtung" UND
            # Dividenden-Guidance-Kontext im Text vorhanden → diesen Soft-Hit ignorieren.
            if "Guidance-Richtung" in label and has_dividend_guidance_ctx:
                # Nur flaggen wenn es AUCH Guidance OHNE Dividenden-Kontext gibt.
                # Einfacher Check: entferne Dividenden-Guidance-Sätze und prüfe nochmal.
                cleaned = DIVIDEND_GUIDANCE_EXCLUSION.sub("", body_text)
                if not re.search(rx, cleaned, re.I):
                    continue  # Alle Guidance-Treffer waren Dividenden-Guidance → kein Flag
            soft_hits.append(label)
    soft_hits = sorted(set(soft_hits))

    all_hits = sorted(set(hard_hits + soft_hits))

    # Verletzungs-Logik:
    # - mind. 1 Hard-Marker → Verstoß (konkrete Zahl vorhanden)
    # - Soft-Marker allein (egal wie viele) → KEIN Verstoß (per CLAUDE.md R23 explizit frei:
    #   Beat/Miss ja-nein + Ausblick angehoben + Rekordumsatz + Dividende bestätigt sind ALLE frei)
    # Soft-Marker werden dennoch in der Ausgabe genannt (informationell, nicht blockierend).
    is_violation = len(hard_hits) >= 1

    if not is_violation:
        return ("clean", all_hits)
    if has_noindex(html):
        return ("gated", all_hits)    # Detail vorhanden, aber noindex = compliant
    return ("VIOLATION", all_hits)    # Detail + indexierbar = R23-Leck


def ci_kopien_pruefen():
    """Warnt, wenn die CI-Kopie in einem Website-Repo nicht mehr diesem Original entspricht (R29: eine Wahrheit)."""
    ich = os.path.abspath(__file__)
    if "/.github/" in ich:
        return
    try:
        original = open(ich, "rb").read()
    except Exception:
        return
    for repo in DEFAULT_REPOS:
        kopie = os.path.join(repo, ".github", "scripts", "r23-guard.py")
        if os.path.isfile(kopie) and open(kopie, "rb").read() != original:
            print(f"HINWEIS: CI-Kopie veraltet: {kopie} - bash /home/mbcap/mb-evolution/scripts/r23-guard-verteilen.sh", file=sys.stderr)


def main():
    ci_kopien_pruefen()
    args = sys.argv[1:]
    strict = "--strict" in args
    changed_only = "--changed" in args   # nur git-geänderte Dateien (für Pre-Push-Hook: blockt NEUE Lecks,
                                          # ohne am bestehenden Backlog jeden Push zu verhindern)
    explicit_files = []
    if "--files" in args:
        i = args.index("--files")
        explicit_files = [a for a in args[i + 1:] if not a.startswith("--")]
    repos = []
    if "--repo" in args:
        i = args.index("--repo")
        repos = [a for a in args[i + 1:] if not a.startswith("--")]

    # POSITIONALE Pfade zaehlen als --files (Fix 15.08.2026): vorher wurden sie stillschweigend
    # verworfen, der Guard scannte die Standard-Repos und meldete einen PASS, der mit der
    # uebergebenen Datei nichts zu tun hatte. Genau so entstand am 07.08. ein protokollierter
    # "r23-guard PASS" ueber drei nie geprueffte EN-Entwuerfe.
    consumed = set()
    for flag in ("--files", "--repo"):
        if flag in args:
            for a in args[args.index(flag) + 1:]:
                if a.startswith("--"):
                    break
                consumed.add(a)
    positional = [a for a in args if not a.startswith("--") and a not in consumed]
    explicit_files += positional

    if not repos:
        repos = DEFAULT_REPOS

    if explicit_files:
        # 08.07.2026: pre-push-Chokepoint (blog-publish-gate.py) uebergibt genau die im Push
        # neuen/geaenderten blog/*.html direkt -- prueft NUR diese, blockt bestehenden Backlog
        # (vor diesem Gate entstandene Lecks) nicht bei unbeteiligten Commits, faengt aber jeden
        # NEUEN Leck sofort. Periodischer Voll-Sweep bleibt: r23-guard.py --repo ... --strict
        # (ohne --files/--changed) scannt weiterhin den kompletten Bestand fuer den Backlog.
        # Pruefbare Typen (15.08.2026 erweitert): der EN-Pfad liefert Entwuerfe als .md/.txt.
        # Vorher endete alles Nicht-.html still in `continue` — Ausgabe "0 geprueft", Exit 0.
        SCANNABLE = (".html", ".htm", ".md", ".markdown", ".txt")
        violations, gated, samples, scanned = [], 0, 0, 0
        unscannable = []
        for path in explicit_files:
            if not os.path.isfile(path):
                unscannable.append((path, "Datei existiert nicht"))
                continue
            if not path.lower().endswith(SCANNABLE):
                unscannable.append((path, "unbekannter Dateityp"))
                continue
            res = scan_file(path)
            if not res:
                unscannable.append((path, "nicht lesbar"))
                continue
            scanned += 1
            status, hits = res
            if status == "VIOLATION":
                violations.append((path, hits))
            elif status == "gated":
                gated += 1
            elif status in ("sample", "approved"):
                samples += 1

        # WIEDERHOLER-STOPEL (06.12.2026, Auftrag a-20261204T110523Z / MBC-81769):
        # distribution-agent hat denselben R23-Sperrfrist-Blocker am 05.12. FÜNFMAL verifiziert
        # statt EINMAL eskaliert und den Lauf zu beenden (Regel seit 01.12. in
        # knowledge/fach/distribution-agent.md GELERNTE REGELN — als Text ignoriert).
        # Mechanik: jede blockierte Datei (VIOLATION oder gated) wird pro Slug + Tag gezählt;
        # ab der 3. Verifikation desselben Blockers am selben Tag beendet sich der Guard mit
        # Exit 4 und STOPP-Anweisung, statt erneut "Blocker bestätigt" zu liefern.
        # Reset bei geänderter Datei (anderes SHA) — ein reparierter Artikel darf neu geprüft werden.
        # R23_WD_STATE (14.12.2026, a-20261213T233554Z): Tests/Isolationsläufe legen den Zähler
        # woanders ab — sonst zählte die guard-fixtures-Suite ihre eigenen Fixtures gegen das
        # LIVE-Statefile und lief nach 2 Läufen selbst in Exit 4 (GUARD-FIXTURES ROT).
        WD_STATE = os.environ.get("R23_WD_STATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "data", "r23-wiederholungen.json")
        wd_state_path = os.path.normpath(WD_STATE)
        try:
            wd = json.load(open(wd_state_path, encoding="utf-8")) if os.path.isfile(wd_state_path) else {}
        except Exception:
            wd = {}
        heute = datetime.date.today().isoformat()
        blocked_paths = [p for p in explicit_files
                         if os.path.isfile(p) and p.lower().endswith((".html", ".htm"))]
        stop_slugs = []
        for path in blocked_paths:
            try:
                html_wd = open(path, encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            res_wd = scan_file(path)
            if not res_wd or res_wd[0] not in ("VIOLATION", "gated"):
                continue  # nicht blockiert → zählt nicht als Wiederholung
            slug = os.path.splitext(os.path.basename(path))[0].lower()
            sha = hashlib.sha256(html_wd.encode("utf-8", errors="replace")).hexdigest()[:16]
            e = wd.get(slug) or {}
            if e.get("date") == heute and e.get("sha") != sha:
                e["count"] = 0  # Inhalt geändert → frische Verifikation, Zähler zurück
            elif e.get("date") != heute:
                e["count"] = 0
            if e.get("count", 0) >= 2:
                stop_slugs.append(slug)
                continue
            e.update({"date": heute, "sha": sha, "count": e.get("count", 0) + 1})
            wd[slug] = e
        # alte Einträge (nicht mehr heute) aufräumen — Datei bleibt klein
        for k in [k for k, v in wd.items() if v.get("date") != heute]:
            del wd[k]
        try:
            os.makedirs(os.path.dirname(wd_state_path), exist_ok=True)
            json.dump(wd, open(wd_state_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        except Exception:
            pass  # Zähler ist Komfort, kein Gate — darf nie den Guard selbst brechen
        if stop_slugs:
            for s in stop_slugs:
                print(f"⛔ STOPP-WIEDERHOLUNG [{s}]: Blocker wurde heute bereits ≥2× verifiziert.")
            print("   Regel (knowledge/fach/distribution-agent.md, 01.12.): EINMAL eskalieren — "
                  "`bash scripts/escalate.sh distribution-agent warn 'R23-Sperrfrist blockt <slug>'` — DANN LAUF BEENDEN.")
            print("   Keine weitere Verifikation desselben Blockers am selben Tag. Exit 4 = NICHT erneut prüfen, nicht weiterarbeiten an diesem Punkt.")
            sys.exit(4)

        print(f"r23-guard (--files): {scanned} Datei(en) geprueft · {gated} gated(noindex) · {samples} sample/approved · {len(violations)} VERSTÖSSE")
        for path, hits in violations:
            print(f"  ✗ R23-LECK: {path}")
            print(f"      Detail-Marker (indexierbar, kein noindex): {', '.join(hits)}")
        # NICHT PRUEFBAR ist kein PASS (15.08.2026). Ein Guard, der ueber eine Datei, die er nie
        # gelesen hat, "0 VERSTOESSE" meldet, ist schlimmer als gar keiner — sein gruener Haken
        # wird als Beleg protokolliert.
        for path, why in unscannable:
            print(f"  ⚠ NICHT PRUEFBAR: {path} ({why})")
        if violations:
            print("FIX: `noindex,follow` setzen + aus Sitemap entfernen, ODER Detail auf Dividenden-Headline kürzen.")
        if unscannable:
            print("Kein Urteil moeglich — diese Pfade wurden NICHT geprueft. Das zaehlt nicht als PASS.")
        # EIN GEFUNDENES LECK BEENDET IMMER MIT 1 — auch ohne --strict (16.08.2026, content-qa).
        #
        # Vorher stand hier `if strict: sys.exit(1)`, sonst fiel der Lauf bis `sys.exit(0)` durch:
        # der Guard DRUCKTE "1 VERSTÖSSE" und meldete dem Aufrufer per Exit-Code trotzdem "sauber".
        # Das war nicht theoretisch — `qa-selfcert-recheck.py:243` ruft genau diesen Modus OHNE
        # --strict und urteilt am Exit-Code (`if rc2 != 0: FAIL`). Ein R23-Leck in einem
        # selbst-zertifizierten HTML-Blog kam damit als "PASS, R23 PASS" aus der Nachpruefung —
        # in der einen Klasse (R16-Fallback-Selbstzertifikat), wo dieser Recheck der letzte
        # Kontrollpunkt ist. Bereits `--strict` uebergebende Aufrufer (blog-publish-gate.py,
        # guard-fixtures-test.sh) sehen keine Aenderung.
        #
        # Absichtlich NUR im --files/positionalen Modus: dort fragt der Aufrufer nach EINEM
        # benannten Artefakt und erwartet ein Urteil darueber. Der Voll-Sweep (--repo) laeuft
        # weiter gegen den Altbestand und braucht --strict, sonst blockte der bekannte Backlog
        # jeden unbeteiligten Lauf.
        if violations:
            sys.exit(1)
        if unscannable:
            sys.exit(2)
        sys.exit(0)

    def changed_blog_files(repo):
        import subprocess
        try:
            out = subprocess.run(["git", "-C", repo, "diff", "--name-only", "HEAD"],
                                 capture_output=True, text=True, timeout=15).stdout
            staged = subprocess.run(["git", "-C", repo, "diff", "--cached", "--name-only"],
                                    capture_output=True, text=True, timeout=15).stdout
            names = set((out + staged).split())
            return [os.path.join(repo, n) for n in names if n.startswith("blog/") and n.endswith(".html")]
        except Exception:
            return []

    violations, gated, samples, scanned = [], 0, 0, 0
    for repo in repos:
        paths = changed_blog_files(repo) if changed_only else sorted(glob.glob(os.path.join(repo, "blog", "*.html")))
        for path in paths:
            res = scan_file(path)
            if not res:
                continue
            scanned += 1
            status, hits = res
            if status == "VIOLATION":
                violations.append((path, hits))
            elif status == "gated":
                gated += 1
            elif status in ("sample", "approved"):
                samples += 1

    print(f"r23-guard: {scanned} Blog-Seiten gescannt · {gated} gated(noindex) · {samples} sample · {len(violations)} VERSTÖSSE")
    for path, hits in violations:
        print(f"  ✗ R23-LECK: {path}")
        print(f"      Detail-Marker (indexierbar, kein noindex): {', '.join(hits)}")
    if violations:
        print("FIX: `noindex,follow` setzen + aus Sitemap entfernen, ODER Detail auf Dividenden-Headline kürzen.")
        if strict:
            sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
