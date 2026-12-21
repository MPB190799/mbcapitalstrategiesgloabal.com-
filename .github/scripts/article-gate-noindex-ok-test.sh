#!/usr/bin/env bash
# Test: Links auf bewusst noindex gestellte Seiten sind nur Warnung, wenn sie in
# .github/scripts/article-gate-noindex-ok.txt stehen (Entscheidung 21.12.2026); sonst Regel-6-Fehler.
set -u
GATE="$(cd "$(dirname "$0")" && pwd)/article-gate.py"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
cd "$T"; mkdir -p blog pages .github/scripts
echo "example.com" > CNAME
cat > blog/alt.html <<'H'
<html><head><meta name="robots" content="noindex"><title>Alt</title></head><body><p>alt</p></body></html>
H
cat > blog/neu.html <<'H'
<html lang="de"><head><title>Neu</title><meta name="description" content="Neu"></head><body><article><h1>Neu</h1>
<p>Text ohne Kennzahlen. <a href="/blog/alt.html">Alt</a></p></article></body></html>
H
cat > blog/nachbar.html <<'H'
<html><head><title>Nachbar</title></head><body><a href="/blog/neu.html">Neu</a></body></html>
H
cat > pages/blog.html <<'H'
<html><head><title>Archiv</title></head><body><a href="/blog/neu.html">Neu</a></body></html>
H
fail=0
out=$(python3 "$GATE" blog/neu.html 2>&1); rc=$?
if [ $rc -eq 0 ] || ! grep -q "noindex-/Redirect-Seite /blog/alt.html" <<<"$out"; then echo "FAIL ohne Liste: rc=$rc"; echo "$out"; fail=1; fi
printf '# Test\n/blog/alt.html\n' > .github/scripts/article-gate-noindex-ok.txt
out=$(python3 "$GATE" blog/neu.html 2>&1); rc=$?
if [ $rc -ne 0 ] || ! grep -q "bewusst noindex" <<<"$out"; then echo "FAIL mit Liste: rc=$rc"; echo "$out"; fail=1; fi
[ $fail -eq 0 ] && echo "OK article-gate-noindex-ok-test"
exit $fail
