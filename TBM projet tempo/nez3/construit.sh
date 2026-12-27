#!/bin/bash
# Construit le moteur, son entourage et le capot en brut, a partir de tes sources, puis dit ce qui a change.
# usage : bash construit.sh <cle du lot>        -> nez3/<cle>/t/moteur0.blend, nez3/<cle>/faces.txt ; environ 30 s
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null 2>&1
D="$SP/nez3/$1"; mkdir -p "$D/t"; rm -f "$D/t/moteur0.blend"
bash "$SP/nez3/b.sh" 280 --python "$W/nez3/$1/src/construire_moteur.py" -- "$W/nez3/$1/t" brut > "$D/construire.log" 2>&1
grep -E "Error|Traceback|File \"|FILE PLEINE|TEMPS|fini en" "$D/construire.log" | tail -12 | cut -c1-300
[ -f "$D/t/moteur0.blend" ] || { echo "PAS DE FICHIER : la construction a echoue, lis $D/construire.log"; exit 1; }
bash "$SP/nez3/b.sh" 120 --python "$W/essais/liste_fus.py" -- "$W/nez3/$1/t/moteur0.blend" 2>&1 | grep "^OBJ" > "$D/faces.txt"
"$PY" -X utf8 - "$W/nez3/essai_base/faces.txt" "$W/nez3/$1/faces.txt" <<'PYE'
import sys
def lit(f): return {l.split("|")[1]: int(l.split("|")[4]) for l in open(f, encoding="utf-8")}
a, b = lit(sys.argv[1]), lit(sys.argv[2]); print("faces (un quadrilatere compte pour une) :", sum(a.values()), "->", sum(b.values()))
for n in sorted(set(a) | set(b)):
    if a.get(n) != b.get(n): print("  %-26s %s -> %s" % (n, a.get(n, "absent"), b.get(n, "ENLEVE")))
PYE
rm -rf "$D/src_ok"; cp -r "$D/src" "$D/src_ok"; rm -rf "$D/src_ok/__pycache__"; echo "copie de secours : nez3/$1/src_ok"
