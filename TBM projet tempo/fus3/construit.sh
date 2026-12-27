#!/bin/bash
# Reconstruit un ou plusieurs modules du fuselage a partir de tes sources, les reunit avec les autres modules de la base commune (en brut : matieres d'apercu, sans textures), puis dit ce qui a change.
# usage : bash construit.sh <cle du lot> <module[,module]>        -> fus3/<cle>/t/fus0.blend (fuselage complet) ; 1 a 5 min selon le module (parametre timeout 600000)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null 2>&1
L=$1; M=$2; D="$SP/fus3/$L"; mkdir -p "$D/t/modules"
for f in "$SP"/fus3/base/t/modules/mod_*; do b=$(basename "$f"); [ -e "$D/t/modules/$b" ] || cp "$f" "$D/t/modules/$b"; done
[ -d "$D/t/decors" ] || cp -r "$SP/fus3/base/t/decors" "$D/t/decors"
if ls "$D/src"/dessins_fus_*.py | while read f; do cmp -s "$f" "$SP/fus3/base/src/$(basename "$f")" || echo x; done | grep -q x; then "$PY" -X utf8 -B "$W/fus3/$L/src/dessiner_fus.py" "$W/fus3/$L/t" > "$D/dessins.log" 2>&1 || { echo "ECHEC des dessins :"; tail -5 "$D/dessins.log"; }; fi
B52WIN="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" BOPT="$O" timeout 560 "$PY" -X utf8 -B "$SP/fuselage/final/construire_tout.py" "$W/fus3/$L/src" "$W/fus3/$L/t" places=2 "modules=$M" seulement=1 > "$D/construire.log" 2>&1
grep -vE "^(peau|vitrage|porte_cabine|escalier|porte_pilote|coffre|cabine|equipements|empennage|karman|immat) +(range)" "$D/construire.log" | tail -6 | cut -c1-400; for m in ${M//,/ }; do grep -E "Error|Traceback|^  File .*fus3" "$D/t/modules/mod_$m.log" | tail -6 | cut -c1-300; grep "^module" "$D/t/modules/mod_$m.log"; done
grep -q "ECHEC" "$D/construire.log" && { echo "LA CONSTRUCTION A ECHOUE : lis fus3/$L/t/modules/mod_<module>.log"; exit 1; }
rm -f "$D/t/fus0.blend"; timeout 280 "$B52" $O --python "$W/fus3/$L/src/construire_fus.py" -- "$W/fus3/$L/t" brut nom=fus0.blend "pieces=$W/fus3/$L/t/modules" < /dev/null > "$D/reunir.log" 2>&1
grep -E "Error|Traceback|decor sans" "$D/reunir.log" | grep -v "gpu_placard" | tail -5 | cut -c1-300; [ -f "$D/t/fus0.blend" ] || { echo "PAS DE FICHIER : lis fus3/$L/reunir.log"; exit 1; }
timeout 120 "$B52" $O --python "$W/essais/liste_fus.py" -- "$W/fus3/$L/t/fus0.blend" < /dev/null 2>&1 | grep "^OBJ" > "$D/faces.txt"
"$PY" -X utf8 - "$W/fus3/base/faces.txt" "$W/fus3/$L/faces.txt" <<'PYE'
import sys
def lit(f): return {l.split("|")[1]: int(l.split("|")[4]) for l in open(f, encoding="utf-8")}
a, b = lit(sys.argv[1]), lit(sys.argv[2]); print("faces (un quadrilatere compte pour une) :", sum(a.values()), "->", sum(b.values()))
for n in sorted(set(a) | set(b)):
    if a.get(n) != b.get(n): print("  %-28s %s -> %s" % (n, a.get(n, "absent"), b.get(n, "ENLEVE")))
PYE
rm -rf "$D/src_ok"; cp -r "$D/src" "$D/src_ok"; rm -rf "$D/src_ok/__pycache__"; echo "construit : fus3/$L/t/fus0.blend ; copie de secours : fus3/$L/src_ok"
