. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
bl "$CO/construire.py" "$TR/peau" brut modules=peau,puits,volet,mecavolet,equipement,gauchissement,jambe,saumon,roue_princ nom=ens.blend 2>&1 | grep -v "^Blender" | tail -1 | cut -c1-200
E="$TR/peau/ens.blend"; V="$TR/peau/vues"
vue() { bl "$CO/voir.py" "$E" "$V" ech=14 taille=1400 "$@" 2>&1 | grep -v "^Blender" | tail -1; }
H=VOLET,GALET_,VIS_I,VIS_E,ECROU,ARBRE,BIELLE_0,BIELLE_1,BIELLE_2,BIELLE_3,BIELLE_4,VERIN_VOLET,MVOLET_CARENAGE
vue centre=172,-6.0,-170.0 dir=.05,-1.0,-.30 large=62 nom=q_LH_ext cache=$H
vue centre=52,-21.0,-172.0 dir=-.25,-1.0,-.22 large=52 nom=q_RH_int cache=$H
vue centre=163,-5.0,-172.0 dir=-.10,-1.0,-.45 large=20 nom=q_ferrure cache=$H
vue centre=215,0.0,-163.0 dir=.10,-1.0,-.55 large=46 nom=q_bout cache=$H,AILERON,TAB
vue centre=37,-21.0,-174.0 dir=.35,-1.0,-.55 large=18 nom=q_ri cache=$H
date
