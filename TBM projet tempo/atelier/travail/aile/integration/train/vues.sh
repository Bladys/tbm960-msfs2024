# vues de pres du train : vues.sh ensemble dossier [ech]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
E="$1"; V="$2"; mkdir -p "$V"; AV="avec=$FD/references/avion.blend"; v() { bl "$CO/voir.py" "$E" "$V" $AV "$@" | grep -v "^Blender\|^$"; }
v centre=76.5,-17.5,-161.5 dir=.35,-.35,-1 large=14 nom=z_fut_haut_ar taille=1300
v centre=78,-29,-157 dir=.45,.10,1 large=12 nom=z_bielle_av taille=1400
v centre=78.5,-38,-157.5 dir=.7,.05,1 large=22 nom=z_compas taille=1400
v centre=81,-50,-161 dir=-1,.1,.25 large=22 nom=z_roue_int taille=1400
v centre=79.5,-50,-161 dir=1,-.05,.45 cache=PORTE_ large=20 nom=z_frein taille=1400
v centre=58,-20.5,-165 dir=.15,-1,.35 large=24 nom=z_verin taille=1500
v centre=48.5,-18.5,-165 dir=.2,-1,.55 large=9 nom=z_verin_oeil taille=1300
