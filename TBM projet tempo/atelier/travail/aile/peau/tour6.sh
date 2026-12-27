. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
E="$TR/peau/ens.blend"; V="$TR/peau/vues"
vue() { bl "$CO/voir.py" "$E" "$V" ech=14 "$@" 2>&1 | grep -v "^Blender" | tail -1; }
vue centre=208,1.0,-164 dir=.25,.75,-1.0 large=22 taille=1200 etat=aileron:15 nom=a_p15
vue centre=208,-2.0,-164 dir=.25,-.75,-1.0 large=22 taille=1200 etat=aileron:-20 nom=a_m20
date
