# le train avant, de la geometrie a l'image finie, sans toucher au projet commun
# usage : bash refonte/outils/essai_train.sh <zone> [modules : roue,bas,corps,phare,verin,direction,trappes,soute | tous] [lettres a cuire : T jambe et mecanisme, S puits et trappes, R roue] [1024 pour un essai, 2048 ou 4096 pour juger] [etapes : dcupf]
#   d dessine les etiquettes, c construit, u cuit, p peint, f finit   ->  refonte/essais/<zone>/projet/TBM960_TRAIN.blend
#   a regarder avec : bl "$S/voir_train.py" "$R/essais/<zone>/projet/TBM960_TRAIN.blend" "$R/<zone>/images" photos=gar_haut taille=1100 ech=32      (en-tete de voir_train.py : vues, photos calees, etat=sortie,compression,braquage,roue)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
Z=$1; MODS=${2:-tous}; L=${3:-TSR}; export ATLAS=${4:-1024}; ET=${5:-dcupf}; E="$R/essais/$Z"; EP="$RP/essais/$Z"; mkdir -p "$EP/projet/texture" "$EP/journaux"; X="$EP/projet/texture"; h() { echo "$1 $(date +%H:%M:%S)"; }; M=""; [ "$MODS" = tous ] || M="modules=$MODS"
"$PY" -X utf8 -B -c "
import os, sys, shutil
a, b = sys.argv[1:]
for f in os.listdir(a):
    if f.endswith(('.png', '.xml')) and not os.path.exists(os.path.join(b, f)):
        try: os.link(os.path.join(a, f), os.path.join(b, f))
        except OSError: shutil.copy2(os.path.join(a, f), os.path.join(b, f))" "$A/projet/texture" "$E/projet/texture"      # liens : aucune place prise
voit() { grep -E "Error|Traceback|assert|triangles|px/in|RESULTAT|finie|absent|sans piece" "$1" | grep -v Deprecation | tail -${2:-6} | cut -c1-220; }
declare -A NOM=([T]=TRAIN [S]=SOUTE [R]=ROUE)
case $ET in *d*) "$PY" -X utf8 -B "$S/dessiner_train.py" "$E" 2>&1 | tail -1 | cut -c1-200; h "etiquettes dessinees";; esac
case $ET in *c*) bl "$S/construire_train.py" "$E" $M > "$EP/journaux/construit.log" 2>&1; voit "$EP/journaux/construit.log" 12; h construit;; esac
case $ET in *u*) bl "$S/cuire_train.py" "$E" "$L" > "$EP/journaux/cuit.log" 2>&1; voit "$EP/journaux/cuit.log" 2; h cuit;; esac
case $ET in *p*) for l in $(echo "$L" | grep -o .); do for q in ALBD COMP NORM; do rm -f "$X/TBM960_${NOM[$l]}_$q.png"; done; done      # retire les liens avant d'ecrire : l'image du projet commun n'est jamais touchee
  "$PY" -X utf8 -B "$S/peindre_train.py" "$E" "$E/projet/texture" "$L" > "$EP/journaux/peint.log" 2>&1; voit "$EP/journaux/peint.log" 3; h peint;; esac
case $ET in *f*) bl "$S/finaliser_train.py" "$E" "$E/projet" > "$EP/journaux/finit.log" 2>&1; voit "$EP/journaux/finit.log" 4; ls -la "$EP/projet/"*.blend | awk '{print $5,$9}'; h fini;; esac
cd "/h/TBM 980/TBM 960"
