. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
E="$TR/peau/ens.blend"; V="$TR/peau/vues"; AV="$FD/references/avion.blend"; H=VOLET,GALET_,VIS_I,VIS_E,ECROU,ARBRE,BIELLE_0,BIELLE_1,BIELLE_2,BIELLE_3,BIELLE_4,VERIN_VOLET,MVOLET_CARENAGE
vue() { bl "$CO/voir.py" "$E" "$V" ech=16 "$@" 2>&1 | grep -v "^Blender" | tail -1; }
vue centre=172,-6.0,-170.0 dir=.05,-1.0,-.30 large=62 taille=1500 nom=q_LH_ext cache=$H
vue avec="$AV" centre=198,-6.0,-168 dir=.35,-1.0,-.55 large=26 taille=1300 nom=f_re_0
vue avec="$AV" vues=DESSUS,DESSOUS taille=1700
date
