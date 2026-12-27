. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
E="$TR/peau/ens.blend"; V="$TR/peau/vues"; AV="$FD/references/avion.blend"
vue() { bl "$CO/voir.py" "$E" "$V" ech=16 "$@" 2>&1 | grep -v "^Blender" | tail -1; }
vue avec="$AV" centre=31,-24.5,-172 dir=.35,-1.0,-.35 large=22 taille=1300 nom=f_ri_0
vue avec="$AV" centre=31,-22.0,-168 dir=.8,.55,-1.0 large=26 taille=1300 nom=f_kar_bf
vue avec="$AV" ortho=1 centre=120,-14,-155 dir=.8576,-.4248,-.29 large=190 ratio=.72 taille=1700 etat=train:1,volet:.25 nom=r_riat
date
