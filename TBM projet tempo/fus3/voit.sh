#!/bin/bash
# Images du fuselage de ton lot (options de voir_fus.py), puis, pour chaque vue photo, planche c_<vue>.jpg = photo | photo + contours verts du modele | modele, et m_<vue>.jpg = melange moitie-moitie.
# usage : bash voit.sh <cle du lot> [fichier=<autre .blend>] photos=hf_pilote,kt_av [gris=1] [taille=900] [ech=40] | centre=x,y,a dir=dx,dy,da large=8 nom=detail [etat=cabine:1] [seul=..] [cache=..]      -> fus3/<cle>/vues/
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null 2>&1
L=$1; shift; F="$W/fus3/$L/t/fus0.blend"; V="$W/fus3/$L/vues"; A=(); PH=""
for a in "$@"; do case "$a" in fichier=*) F="${a#fichier=}";; photos=*) PH="${a#photos=}"; A+=("$a");; *) A+=("$a");; esac; done
mkdir -p "$V"; timeout 540 "$B52" $O --python "$W/fus3/$L/src/voir_fus.py" -- "$F" "$V" "${A[@]}" < /dev/null 2>&1 | grep -E "Error|Traceback|TEMPS|COORDINATION|inconnu" | tail -5
cd "$SP/fuselage"; for v in ${PH//,/ }; do "$PY" -X utf8 superpose_fus.py "$V" $v "$V/c_$v.jpg" trois; "$PY" -X utf8 superpose_fus.py "$V" $v "$V/m_$v.jpg" melange; done; [ -z "$PH" ] && ls -t "$V" | head -4
exit 0
