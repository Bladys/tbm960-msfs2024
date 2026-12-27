# ailes, train principal ou cales, de la geometrie a l'image finie, sans toucher au dossier commun
# usage : bash refonte/outils/essai_atelier.sh <zone> <famille : aile | cales> [modules separes par des virgules | tous] [lettres a cuire] [1024 pour un essai, 2048 ou 4096 pour juger] [etapes : dcupef]
#   aile, modules : peau saumon volet mecavolet gauchissement jambe roue_princ puits equipement ; lettres : W peau, Y voilure (volets, gouvernes, portes), J train principal, X mecanisme
#   d dessine les etiquettes, c construit, u cuit, p peint, e etiquettes, f finit   ->  refonte/essais/<zone>/projet/TBM960_AILES.blend (ou TBM960_CALES.blend)
#   a regarder avec : bl "$CO/voir.py" "$TRZ/projet/TBM960_AILES.blend" "$R/<zone>/images" photos=... vues=TRAIN taille=1100 ech=32 etat=train:.5      (en-tete de voir.py ; $CO et $FD : refonte/atelier/commun et la famille)
Z=$1; FAM=$2; MODS=${3:-tous}; L=$4; T_=${5:-1024}; ET=${6:-dcupef}
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" "$FAM"; export ATLAS=$T_
BASE="$TR"; TR="$R/essais/$Z"; EP="$RP/essais/$Z"; mkdir -p "$EP/projet/texture" "$EP/journaux" "$EP/modules"; X="$EP/projet/texture"; h() { echo "$1 $(date +%H:%M:%S)"; }; M=""; [ "$MODS" = tous ] || M="modules=$MODS"
"$PY" -X utf8 -B -c "
import os, sys, shutil
a, b = sys.argv[1:]
def lie(p, q, bon):
    if not os.path.isdir(p): return
    for f in os.listdir(p):
        if bon(f) and not os.path.exists(os.path.join(q, f)):
            try: os.link(os.path.join(p, f), os.path.join(q, f))
            except OSError: shutil.copy2(os.path.join(p, f), os.path.join(q, f))
lie(a + '/projet/texture', b + '/projet/texture', lambda f: f.endswith(('.png', '.xml')))
for f in os.listdir(a + '/modules') if os.path.isdir(a + '/modules') else ():
    if f.startswith('mod_') and not os.path.exists(b + '/modules/' + f): shutil.copy2(a + '/modules/' + f, b + '/modules/' + f)" "$BASE" "$TR"
voit() { grep -E "Error|Traceback|assert|triangles|px/in|RESULTAT|CONSTRUIT|ECHEC|finie|absent|decor sans" "$1" | grep -v Deprecation | tail -${2:-6} | cut -c1-220; }
MAT=$("$PY" -X utf8 -B -c "import sys; sys.path.insert(0, sys.argv[1]); import chemin, famille as FA; print(' '.join('TBM960_' + n for l, n, t in FA.ATLAS if l in sys.argv[2]))" "$CO" "$L" | tr -d '\r')
case $ET in *d*) for m in $([ "$MODS" = tous ] && "$PY" -X utf8 -c "import sys;sys.path.insert(0,r'$CO');import chemin,famille;print(' '.join(famille.MODULES))" | tr -d '\r' || echo $MODS | tr , ' '); do "$PY" -X utf8 -B "$CO/dessiner.py" $m 2>&1 | tail -1 | cut -c1-160; done; h "etiquettes dessinees";; esac
case $ET in *c*) "$PY" -X utf8 -B "$CO/construire_tout.py" "$TR" places=1 $M seulement=1 > "$EP/journaux/construit.log" 2>&1; bl "$CO/construire.py" "$TR" "pieces=$TR/modules" $M >> "$EP/journaux/construit.log" 2>&1; voit "$EP/journaux/construit.log" 14; h construit;; esac
case $ET in *u*) bl "$CO/cuire.py" "$TR" $L > "$EP/journaux/cuit.log" 2>&1; voit "$EP/journaux/cuit.log" 2; h cuit;; esac
case $ET in *p*) for n in $MAT; do for q in ALBD COMP NORM; do rm -f "$X/${n}_$q.png"; done; done; "$PY" -X utf8 -B "$CO/peindre.py" "$TR" "$TR/projet/texture" $L > "$EP/journaux/peint.log" 2>&1; voit "$EP/journaux/peint.log" 3; h peint;; esac
case $ET in *e*) rm -f "$X"/TBM960_*ETIQUETTES_*.png; "$PY" -X utf8 -B "$CO/etiquettes.py" "$TR" "$TR/projet/texture" 2>&1 | tail -1 | cut -c1-200; h etiquettes;; esac
case $ET in *f*) bl "$CO/finaliser.py" "$TR" "$TR/projet" > "$EP/journaux/finit.log" 2>&1; voit "$EP/journaux/finit.log" 4; ls -la "$EP/projet/"*.blend | awk '{print $5,$9}'; h fini;; esac
cd "/h/TBM 980/TBM 960"
