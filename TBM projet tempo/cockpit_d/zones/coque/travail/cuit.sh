#!/bin/bash
# cuit.sh : cuisson de l'essai (reprise si Blender tombe) puis vues avant / apres
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail"
for k in 1 2 3; do rm -f essai/texture/CKP_COQUE_NORM.png; echo 'textures.py -- uv cuire final essai' > tache.txt; bash tache.sh; [ -f essai/texture/CKP_COQUE_NORM.png ] && break; done
[ -f essai/texture/CKP_COQUE_NORM.png ] || exit 1
printf 'coin_porte.py -- neuf ech=48 w=1440 jour\ncoin_porte.py -- neuf ech=48 w=1440 essai jour\ncoin_porte.py -- neuf ech=48 w=1440 essai jour rasant\n' > tache.txt; bash tache.sh
