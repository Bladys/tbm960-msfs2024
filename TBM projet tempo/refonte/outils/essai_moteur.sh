# le moteur, son entourage et le capot, de la geometrie a l'image finie, sans toucher au projet commun
# usage : bash refonte/outils/essai_moteur.sh <zone> [lettres a cuire : N entourage et tuyaux, M moteur, I dedans du capot, K capot, W, G] [definition : 1024 pour un essai, 2048 pour juger] [etapes : dcupf] [PIECE1,PIECE2 : ne cuit que ces pieces, 8 secondes chacune ; les autres restent vides, a remplacer par contexte= dans regarde.py]
#   d dessine les etiquettes, c construit (tout le moteur, 80 s), u cuit, p peint, f finit   ->  refonte/essais/<zone>/projet/TBM960_MOTEUR.blend, a regarder avec refonte/outils/regarde.py (video=854,877 etat=capot_g:1)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
Z=$1; L=${2:-N}; export ATLAS=${3:-1024}; ET=${4:-dcupf}; export SEULS="$5"; E="$R/essais/$Z"; EP="$RP/essais/$Z"; mkdir -p "$EP/projet/texture" "$EP/journaux"; X="$EP/projet/texture"; h() { echo "$1 $(date +%H:%M:%S)"; }
"$PY" -X utf8 -B -c "
import os, sys, shutil
a, b = sys.argv[1:]
for f in os.listdir(a):
    if f.endswith(('.png', '.xml')) and not os.path.exists(os.path.join(b, f)):
        try: os.link(os.path.join(a, f), os.path.join(b, f))
        except OSError: shutil.copy2(os.path.join(a, f), os.path.join(b, f))" "$A/projet/texture" "$E/projet/texture"      # liens : aucune place prise
voit() { grep -E "Error|Traceback|assert|triangles|px/in|RESULTAT|finie|absent" "$1" | grep -v Deprecation | tail -${2:-6} | cut -c1-220; }
declare -A NOM=([M]=MOTEUR [N]=ALENTOUR [I]=CAPOT_INT [K]=CAPOT [W]=GAUFRE [G]=TAMIS)
case $ET in *d*) "$PY" -X utf8 -B "$S/decors.py" "$E" 2>&1 | tail -1 | cut -c1-200; h "etiquettes dessinees";; esac
case $ET in *c*) bl "$S/construire_moteur.py" "$E" > "$EP/journaux/construit.log" 2>&1; voit "$EP/journaux/construit.log" 10; h construit;; esac
case $ET in *u*) for l in $(echo "$L" | grep -o .); do bl "$S/cuire_moteur.py" "$E" $l > "$EP/journaux/cuit_$l.log" 2>&1; voit "$EP/journaux/cuit_$l.log" 2; done; h cuit;; esac
case $ET in *p*) for l in $(echo "$L" | grep -o .); do for q in ALBD COMP NORM; do rm -f "$X/TBM960_${NOM[$l]}_$q.png"; done; "$PY" -X utf8 -B "$S/peindre_moteur.py" "$E" "$E/projet/texture" $l > "$EP/journaux/peint_$l.log" 2>&1; voit "$EP/journaux/peint_$l.log" 2; done; h peint;; esac      # retire les liens avant d'ecrire : l'image du projet commun n'est jamais touchee
case $ET in *f*) bl "$S/finaliser_moteur.py" "$E" "$E/projet" > "$EP/journaux/finit.log" 2>&1; voit "$EP/journaux/finit.log" 4; ls -la "$EP/projet/"*.blend | awk '{print $5,$9}'; h fini;; esac
cd "/h/TBM 980/TBM 960"
