#!/usr/bin/env python3
"""Korrigiert bekannte Falschschreibungen von Firmennamen in Blog-Artikeln.

Entstehen v. a. bei Artikeln, die aus Video-Transkripten generiert werden
(z. B. "Flex Energy" statt FLEX LNG). Läuft automatisch vor jedem Deploy
(post-publish.sh). Neue Fälle einfach unten in FIXES ergänzen.

Nutzung im Repo-Root: python3 .claude/scripts/fix-names.py [dateien…]
"""
import glob
import sys

# (falsch, richtig) — Reihenfolge zählt: spezifischere Muster zuerst
FIXES = [
    ("Flex Energy (Flex LNG)", "FLEX LNG"),
    ("Flex Energy", "FLEX LNG"),
    ("Valenius Wilhelmsen", "Wallenius Wilhelmsen"),
    ("Valenius der", "Wallenius der"),
    ("Medical Property Trust", "Medical Properties Trust"),
    ("MAIN Street Capital", "Main Street Capital"),
    ("MAIN Street,", "Main Street,"),
    ("K-Equivalent-Units", "Car Equivalent Units"),
]


def main():
    files = sys.argv[1:] or sorted(glob.glob("blog/*.html"))
    changed = 0
    for f in files:
        s = open(f, encoding="utf-8").read()
        o = s
        for wrong, right in FIXES:
            s = s.replace(wrong, right)
        if s != o:
            open(f, "w", encoding="utf-8").write(s)
            changed += 1
            print("korrigiert:", f)
    print(f"{changed} Datei(en) mit Namenskorrekturen")


if __name__ == "__main__":
    main()
