# un module du fuselage, de la geometrie a l'image finie, sans toucher au projet commun
# usage : bash refonte/outils/essai_module.sh <zone> <modules,separes,par,virgules> <lettres a cuire> [definition : 1024 pour un essai, 2048 pour juger] [etapes : dcupf]
#   d dessine les etiquettes, c construit, u cuit, p peint, f finit   ->  refonte/essais/<zone>/projet/TBM960_FUSELAGE.blend, a regarder avec refonte/outils/regarde.py
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
SF="$R/cabine_parois/arbre/src/fuselage"; "$PY" -X utf8 -B "$R/cabine_parois/outils/arbre.py" "$S" "$R/cabine_parois/arbre/src" || exit 1
Z=$1; MODS=$2; L=$3; export ATLAS=${4:-1024}; ET=${5:-dcupf}; E="$R/essais/$Z"; EP="$RP/essais/$Z"; mkdir -p "$EP/projet/texture" "$EP/journaux"; X="$EP/projet/texture"; h() { echo "$1 $(date +%H:%M:%S)"; }
NOMS=$("$PY" -X utf8 -B -c "import sys; sys.path.insert(0, sys.argv[1]); import jeux_fus as J; print(' '.join(J.JEUX[l]['mat'] for l in sys.argv[2] if l in J.JEUX))" "$SF" "$L" | tr -d '\r')
"$PY" -X utf8 -B -c "
import os, sys, shutil
a, b = sys.argv[1:]
for f in os.listdir(a):
    if f.endswith(('.png', '.xml')) and not os.path.exists(os.path.join(b, f)):
        try: os.link(os.path.join(a, f), os.path.join(b, f))
        except OSError: shutil.copy2(os.path.join(a, f), os.path.join(b, f))" "$A/projet/texture" "$E/projet/texture"      # liens : aucune place prise
voit() { grep -E "Error|Traceback|assert|triangles|px/in|RESULTAT|finie|ecart" "$1" | grep -v Deprecation | tail -${2:-6} | cut -c1-220; }
case $ET in *d*) for m in $(echo $MODS | tr , ' '); do [ -f "$SF/dessins_fus_$m.py" ] && "$PY" -X utf8 -B "$SF/dessiner_fus.py" "$E" $m 2>&1 | tail -1 | cut -c1-200; done; h "etiquettes dessinees";; esac
case $ET in *c*) bl "$SF/construire_fus.py" "$E" modules=$MODS nom=fus1.blend > "$EP/journaux/construit.log" 2>&1; voit "$EP/journaux/construit.log" 12; h construit;; esac
case $ET in *u*) bl "$SF/cuire_fus.py" "$E" $L > "$EP/journaux/cuit.log" 2>&1; voit "$EP/journaux/cuit.log" 2; h cuit;; esac
case $ET in *u*|*r*) SF_RELIEF="$SF" "$PY" -X utf8 -B "$R/cabine_parois/outils/relief_parois.py" "$E" 2>&1 | tail -4 | cut -c1-200; h relief;; esac
case $ET in *p*) for n in $NOMS TBM960_ETIQUETTES; do for q in ALBD COMP NORM; do rm -f "$X/${n}_$q.png"; done; done      # retire les liens avant d'ecrire : l'image du projet commun n'est jamais touchee
  "$PY" -X utf8 -B "$SF/peindre_fus.py" "$E" "$E/projet/texture" $L > "$EP/journaux/peint.log" 2>&1; "$PY" -X utf8 -B "$SF/etiquettes_fus.py" "$E" "$E/projet/texture" >> "$EP/journaux/peint.log" 2>&1; grep -E "Error|Traceback" "$EP/journaux/peint.log" | tail -4 | cut -c1-220
  for f in "$AP/projet/texture/TBM960_ETIQUETTES_"*.png; do b=$(basename "$f"); [ -e "$X/$b" ] || cp "$f" "$X/$b"; done; h peint;; esac
case $ET in *f*) bl "$SF/finaliser_fus.py" "$E" "$E/projet" > "$EP/journaux/finit.log" 2>&1; voit "$EP/journaux/finit.log" 4; h fini;; esac
cd "$P" 2>/dev/null || cd "/h/TBM 980/TBM 960"
