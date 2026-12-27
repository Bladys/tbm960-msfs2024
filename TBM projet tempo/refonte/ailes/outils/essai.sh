# essai des ailes : construit seulement les modules changes (un seul Blender a la fois), reunit toute la famille, cuit, peint et finit les planches demandees. Rien n'est ecrit hors de refonte/essais/<dossier>.
# usage : bash refonte/ailes/outils/essai.sh <dossier d'essai, p. ex. ailes> <modules a refaire, virgules | rien> <lettres : WYX> <1024 | 2048 | 4096> <etapes : dcupef> ; journaux dans refonte/essais/<dossier>/journaux, resume dans suite.log
Z=$1; MODS=$2; L=$3; T_=${4:-1024}; ET=${5:-dcupef}
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" aile; export ATLAS=$T_ LIMITE="${LIMITE:-2400}"
BASE="$TR"; TR="$R/essais/$Z"; EP="$RP/essais/$Z"; mkdir -p "$EP/projet/texture" "$EP/journaux" "$EP/modules"; X="$EP/projet/texture"; SU="$EP/journaux/suite.log"
h() { echo "$1 $(date +%H:%M:%S)" >> "$SU"; }; voit() { grep -E "Error|Traceback|assert|triangles|px/in|RESULTAT|ECHEC|finie|absent|decor sans|refuse|SystemExit|ilot" "$1" | grep -v Deprecation | tail -${2:-6} | cut -c1-240 >> "$SU"; }
echo "=== essai $Z modules=$MODS lettres=$L taille=$T_ etapes=$ET $(date +%H:%M:%S)" >> "$SU"
"$PY" -X utf8 -B -c "
import os, sys, shutil
a, b = sys.argv[1:]
p, q = a + '/projet/texture', b + '/projet/texture'
for f in os.listdir(p) if os.path.isdir(p) else ():
    if f.endswith(('.png', '.xml')) and not os.path.exists(os.path.join(q, f)): shutil.copy2(os.path.join(p, f), os.path.join(q, f))
for f in os.listdir(a + '/modules'):
    if f.startswith('mod_') and not os.path.exists(b + '/modules/' + f): shutil.copy2(a + '/modules/' + f, b + '/modules/' + f)" "$BASE" "$TR"
MAT=$("$PY" -X utf8 -B -c "import sys; sys.path.insert(0, sys.argv[1]); import chemin, famille as FA; print(' '.join('TBM960_' + n for l, n, t in FA.ATLAS if l in sys.argv[2]))" "$CO" "$L" | tr -d '\r')
case $ET in *d*) for m in $(echo $MODS | tr , ' '); do "$PY" -X utf8 -B "$CO/dessiner.py" $m 2>&1 | tail -1 | cut -c1-160 >> "$SU"; done; h "etiquettes dessinees";; esac
case $ET in *c*)
  for m in $(echo $MODS | tr , ' '); do [ "$m" = rien ] && continue; bl "$CO/construire.py" "$TR" "module=$m" "dans=$TR/modules" > "$EP/journaux/mod_$m.log" 2>&1 || { h "ECHEC du module $m"; voit "$EP/journaux/mod_$m.log" 12; tail -5 "$EP/journaux/mod_$m.log" >> "$SU"; exit 1; }; voit "$EP/journaux/mod_$m.log" 2; grep -q "^range" "$EP/journaux/mod_$m.log" || { h "ECHEC du module $m (pas range)"; tail -8 "$EP/journaux/mod_$m.log" >> "$SU"; exit 1; }; done
  bl "$CO/construire.py" "$TR" "pieces=$TR/modules" > "$EP/journaux/construit.log" 2>&1; voit "$EP/journaux/construit.log" 14; h construit;; esac
case $ET in *u*) bl "$CO/cuire.py" "$TR" $L > "$EP/journaux/cuit.log" 2>&1; voit "$EP/journaux/cuit.log" 4; h cuit;; esac
case $ET in *p*) for n in $MAT; do for q in ALBD COMP NORM; do rm -f "$X/${n}_$q.png"; done; done; "$PY" -X utf8 -B "$CO/peindre.py" "$TR" "$TR/projet/texture" $L > "$EP/journaux/peint.log" 2>&1; voit "$EP/journaux/peint.log" 4; h peint;; esac
case $ET in *e*) rm -f "$X"/TBM960_*ETIQUETTES_*.png; "$PY" -X utf8 -B "$CO/etiquettes.py" "$TR" "$TR/projet/texture" 2>&1 | tail -1 | cut -c1-200 >> "$SU"; h etiquettes;; esac
case $ET in *f*) bl "$CO/finaliser.py" "$TR" "$TR/projet" > "$EP/journaux/finit.log" 2>&1; voit "$EP/journaux/finit.log" 4; ls -la "$EP/projet/"*.blend | awk '{print $5,$9}' >> "$SU"; h fini;; esac
echo "FIN $(date +%H:%M:%S)" >> "$SU"
