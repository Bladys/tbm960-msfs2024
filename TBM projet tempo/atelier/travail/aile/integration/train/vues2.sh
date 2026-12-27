. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
E="$1"; V="$2"; mkdir -p "$V"; AV="avec=$FD/references/avion.blend"; v() { bl "$CO/voir.py" "$E" "$V" $AV "$@" | grep -v "^Blender\|^$"; }
v etat=train:1 centre=57,-21,-157 dir=0,-1,.001 large=50 ortho=1 taille=1600 ratio=.6 nom=ferme
v centre=80.3,-30.2,-157.6 dir=.75,-.05,.75 large=9 nom=chape taille=1300
v centre=80.3,-30.2,-157.6 dir=.35,.25,-1 cache=PORTE_JAMBE,PORTE_COL,PORTE_SUPPORT large=9 nom=chape_ar taille=1300
v vues=TRAIN,TRAIN_INT,TRAIN_AR,TRAIN_AV,PUITS,PUITS_AR
v etat=train:.45 vues=TRAIN,PUITS_AR
