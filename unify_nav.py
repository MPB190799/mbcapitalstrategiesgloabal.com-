#!/usr/bin/env python3
"""
unify_nav.py — gives every sub page of mbcapitalstrategiesglobal.com the same navbar.

Background (Dec 2026): sub pages carried ~8 different top navigations (full navbar,
mini navbar, German-site header.nav, inline-styled <header>, empty placeholders) and
52 pages had none at all. This script:

1. Finds the leading navigation block(s) directly after <body> (skipping comments,
   scripts, ad slots). A block counts as navigation if it is a <nav> with a nav-like
   class/id/aria-label (not breadcrumbs) or a <header> without <h1> and with >=2 links.
2. Replaces them with the canonical navbar (NAV_TEMPLATE below, absolute URLs).
   Pages that had no full fixed navbar get class "mbg-sticky" (sticky instead of fixed),
   because their layout has no top padding for a fixed bar.
3. Pages without main.js get /js/mbg-nav.js (menu toggle + dropdowns only).

Skips index.html, redirect stubs and Google verification files. Idempotent.
Run from repo root: python3 unify_nav.py
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
NAV_TEMPLATE = re.sub(r'^<!--.*?-->\s*', '', open(os.path.join(BASE, 'assets', 'nav-canonical.html'), encoding='utf-8').read().strip(), flags=re.S)
SKIP_DIRS = {'.git', 'node_modules', '.github', '.claude'}
NAV_SCRIPT = '<script src="/js/mbg-nav.js" defer></script>'


def balanced_end(html, start, tag):
    """Index after the matching </tag> for the element starting at `start`."""
    depth = 0
    for m in re.finditer(r'<(/?)%s\b[^>]*>' % tag, html[start:], re.I):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start + m.end()
    return -1


SKIPPABLE = re.compile(
    r'\s+|<!--.*?-->|<script\b.*?</script>|<noscript\b.*?</noscript>|<ins\b.*?</ins>'
    r'|<div\b[^>]*>\s*</div>',  # leere Deko-Elemente (Hintergrund, Fortschrittsbalken)
    re.S | re.I)


def is_nav_like(tag, open_tag, block):
    low = open_tag.lower()
    if 'breadcrumb' in low:
        return False
    if tag == 'nav':
        cls = re.search(r'class="([^"]*)"', open_tag)
        classes = cls.group(1).split() if cls else []
        if any(c in ('navbar', 'site-nav', 'nav', 'main-nav', 'top-nav') for c in classes):
            return True
        if 'id="main-nav"' in open_tag or 'id="navbar"' in open_tag:
            return True
        label = re.search(r'aria-label="([^"]*)"', open_tag)
        return bool(label and re.search(r'site|main|primary|navigation', label.group(1), re.I))
    # header
    return '<h1' not in block.lower() and block.lower().count('<a ') >= 2 and len(block) < 8000


def process(html):
    body = re.search(r'<body[^>]*>', html)
    if not body:
        return html, 'no-body'
    pos = body.end()
    first_block_start = None
    removed = []
    while True:
        m = SKIPPABLE.match(html, pos)
        if m and m.end() > pos:
            pos = m.end()
            continue
        # Ausgeblendete Banner (z. B. Sale-Leiste mit display:none) überspringen
        hd = re.match(r'<div\b[^>]*display:\s*none[^>]*>', html[pos:], re.I)
        if hd:
            end = balanced_end(html, pos, 'div')
            if end > 0:
                pos = end
                continue
        t = re.match(r'<(nav|header)\b[^>]*>', html[pos:], re.I)
        if not t:
            break
        tag = t.group(1).lower()
        end = balanced_end(html, pos, tag)
        if end < 0:
            break
        block = html[pos:end]
        if not is_nav_like(tag, t.group(0), block):
            break
        if first_block_start is None:
            first_block_start = pos
        removed.append((pos, end, block))
        pos = end

    had_fixed_full = any('<ul class="nav-menu"' in b and 'mbg-sticky' not in b for _, _, b in removed)
    nav = NAV_TEMPLATE if had_fixed_full else NAV_TEMPLATE.replace('class="navbar"', 'class="navbar mbg-sticky"', 1)

    if removed:
        # Blöcke von hinten entfernen, Kanon an Stelle des ersten setzen
        for start, end, _ in reversed(removed[1:]):
            html = html[:start] + html[end:]
        s, e, _ = removed[0]
        html = html[:s] + nav + html[e:]
        status = 'replaced'
    else:
        html = html[:body.end()] + '\n' + nav + '\n' + html[body.end():]
        status = 'inserted'

    if 'main.min.js' not in html and 'main.js' not in html and NAV_SCRIPT not in html:
        html = html.replace('</body>', NAV_SCRIPT + '\n</body>', 1)
    return html, status


def main():
    stats = {}
    warn = []
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith('.html'):
                continue
            path = os.path.join(root, name)
            rel = os.path.relpath(path, BASE)
            html = open(path, encoding='utf-8').read()
            if rel == 'index.html' or rel.startswith('assets' + os.sep) or re.match(r'google[0-9a-f]+\.html$', name) or 'http-equiv="refresh"' in html:
                continue
            new, status = process(html)
            stats[status] = stats.get(status, 0) + 1
            if new.count('id="navMenu"') != 1 or new.count('id="navbar"') != 1:
                warn.append(rel)
            if new != html:
                open(path, 'w', encoding='utf-8').write(new)
    print(stats)
    if warn:
        print('PRÜFEN (doppelte Nav-IDs):', len(warn), file=sys.stderr)
        for w in warn:
            print('  ', w, file=sys.stderr)


if __name__ == '__main__':
    main()
