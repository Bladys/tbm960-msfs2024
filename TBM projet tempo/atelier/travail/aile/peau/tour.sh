. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
bl "$CO/construire.py" "$TR/peau" brut modules=peau,puits,volet,mecavolet,equipement,gauchissement,jambe,saumon,roue_princ nom=ens.blend 2>&1 | grep -v "^Blender" | tail -3 | cut -c1-200
bl "$TR/peau/croise.py" "$TR/peau/ens.blend" volet+aileron 2>&1 | grep -v "^Blender" > "$TR/peau/croise_va.txt"; tail -1 "$TR/peau/croise_va.txt"
E="$TR/peau/ens.blend"; V="$TR/peau/vues"
vue() { bl "$CO/voir.py" "$E" "$V" ech=14 taille=1300 "$@" 2>&1 | grep -v "^Blender" | tail -1; }
vue centre=159.6,-4.6,-167.2 dir=.25,1.0,-.85 large=9 nom=w_sp_fer etat=aileron:20
vue centre=195.5,-0.9,-166.5 dir=.35,1.0,-.75 large=11 nom=w_sp_bout etat=aileron:20
vue centre=130,-9.0,-173.0 dir=-.35,-.42,-1.0 large=60 nom=v_cove etat=volet:1
vue centre=186,-3.5,-170.0 dir=-.25,-.42,-1.0 large=30 nom=v_cove_e etat=volet:1
vue centre=42,-20.5,-176.0 dir=.45,-.42,-1.0 large=26 nom=v_cove_i etat=volet:1
date
