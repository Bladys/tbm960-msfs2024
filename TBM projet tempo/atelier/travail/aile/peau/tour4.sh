. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
E="$TR/peau/ens.blend"; V="$TR/peau/vues"; AV="$FD/references/avion.blend"
vue() { bl "$CO/voir.py" "$E" "$V" avec="$AV" ech=16 "$@" 2>&1 | grep -v "^Blender" | tail -1; }
vue centre=31,-24.5,-172 dir=.35,-1.0,-.35 large=22 taille=1300 nom=f_ri_0
vue centre=33,-23.5,-174 dir=.45,-.75,-1.0 large=24 taille=1300 nom=f_ri_1 etat=volet:1
vue centre=31,-22.0,-168 dir=.8,.55,-1.0 large=26 taille=1300 nom=f_kar_bf
vue centre=31,-15.5,-145 dir=.7,1.0,.35 large=60 taille=1400 nom=f_kar_dessus
vue centre=31,-20.0,-128 dir=.55,.25,1.0 large=26 taille=1300 nom=f_kar_ba
vue centre=31,-25.0,-150 dir=.45,-1.0,.25 large=60 taille=1400 nom=f_kar_dessous
vue centre=198,-6.0,-168 dir=.35,-1.0,-.55 large=26 taille=1300 nom=f_re_0
vue centre=198,-6.0,-170 dir=.35,-.65,-1.0 large=28 taille=1300 nom=f_re_1 etat=volet:1
date
