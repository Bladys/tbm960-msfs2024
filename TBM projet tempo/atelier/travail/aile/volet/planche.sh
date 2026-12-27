# vues de controle en couleur : planche.sh <sous-dossier>
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; S="$TR/volet/vues/$1"; mkdir -p "$S"; B="$TR/volet/ensb.blend"
v() { bl "$CO/voir.py" "$B" "$S" "$@" taille=1300 2>&1 | grep -i "rror\|Trace"; }
v centre=200.8,-7.5,-179 dir=1,-.18,-.35 large=18 nom=e34 etat=volet:1 & P1=$!
v centre=33,-29,-190 dir=-1,-.12,-.45 large=26 nom=i34 etat=volet:1; wait $P1
v centre=200.8,-4.6,-174 dir=.75,-.7,-.3 large=18 nom=e0 etat=volet:0 & P2=$!
v centre=200.8,-10,-180 dir=.9,-.5,-.75 large=20 nom=e34b etat=volet:1; wait $P2
