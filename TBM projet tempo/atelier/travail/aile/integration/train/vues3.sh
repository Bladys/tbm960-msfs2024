. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
E="$1"; V="$2"; mkdir -p "$V" "$V/demi"; AV="avec=$FD/references/avion.blend"; v() { bl "$CO/voir.py" "$E" "$V" $AV "$@" | grep -v "^Blender\|^$" | grep -v "^RENDU"; }
v etat=train:1 centre=57,-21,-157 dir=0,-1,.001 large=50 ortho=1 taille=1600 ratio=.6 nom=ferme
v vues=TRAIN,TRAIN_AR,PUITS_AR
bl "$CO/voir.py" "$E" "$V/demi" $AV etat=train:.45 vues=TRAIN,TRAIN_AR,PUITS_AR | grep -i error
v centre=79.3,-29.8,-157.6 dir=.6,.1,1 cache=PORTE_JAMBE,PORTE_COL,PORTE_SUPPORT,PORTE_FERRURE large=11 nom=chape_av taille=1300
v centre=75.5,-20,-161 dir=.2,-.55,-1 large=14 nom=fut_haut taille=1300 etat=train:.45
