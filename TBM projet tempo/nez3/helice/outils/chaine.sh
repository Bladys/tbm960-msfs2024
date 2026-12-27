#!/bin/bash
# chaine complete de l'helice : construire, cuire, peindre, finaliser, exporter, verifier ; s'arrete a la premiere erreur
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" >/dev/null 2>&1
H="$W/nez3/helice"; S="$H/src"; T="$H/t"; PR="$H/projet"; L="$SP/nez3/helice/t/journal"; mkdir -p "$L" "$SP/nez3/helice/projet/texture"
DE=${1:-1}; A=${2:-9}
etape() { n=$1; shift; [ $n -lt $DE ] && return 0; [ $n -gt $A ] && exit 0; echo "== $n $(date +%T) $1"; shift; "$@"; r=$?; if [ $r != 0 ]; then echo "ECHEC etape $n code $r"; exit $r; fi; }
lance() { f=$1; shift; "$@" > "$L/$f.txt" 2>&1; r=$?; grep -n "Traceback\|Error\|ECHEC\|TEMPS DEPASSE\|FILE PLEINE" "$L/$f.txt" | head -8; if grep -q "Traceback\|FILE PLEINE" "$L/$f.txt"; then tail -12 "$L/$f.txt"; return 1; fi; tail -3 "$L/$f.txt" | cut -c1-300; return $r; }
etape 1 construire lance construire bash "$SP/nez3/b.sh" 300 --python "$S/construire.py" -- "$T"
etape 2 cuire lance cuire bash "$SP/nez3/b.sh" 1500 --python "$S/cuire.py" -- "$T"
etape 3 peindre lance peindre "$PY" -X utf8 -B "$S/peindre.py" "$T" "$PR/texture"
etape 4 finaliser lance finaliser bash "$SP/nez3/b.sh" 300 --python "$S/finaliser.py" -- "$T" "$PR"
etape 5 exporter lance exporter bash "$SP/nez3/b.sh" 900 --python "$S/exporter.py" -- "$PR"
etape 6 verifier lance verifier "$PY" -X utf8 -B "$S/verifier_export.py" "$PR/model"
[ $A -ge 6 ] && { grep -c "^ok" "$L/verifier.txt"; grep -n "ECHEC\|KO\|echec" "$L/verifier.txt" | head; rm -rf "$SP/nez3/helice/src_ok"; cp -r "$SP/nez3/helice/src" "$SP/nez3/helice/src_ok"; echo "FINI $(date +%T)"; }
