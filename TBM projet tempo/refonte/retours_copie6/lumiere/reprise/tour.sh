#!/bin/bash
# tour.sh geo|calcul|mesure : essai du raccord sur les copies (formes de la copie 6)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; W="H:/TBM 980/TBM 960/TBM projet tempo"; L=refonte/retours_copie6/lumiere; R=$L/reprise
[ $1 = geo ] && { LIMITE=600 bash $L/bl_gpu.sh $R/geo.txt "$W/refonte/porte6/src/raccord_lumiere.py" geo "fus=$W/$L/fus" "sortie=$W/$R/geo.npz" "zones=$W/$L/zones"; grep "points\|ecrite\|Error\|line" $R/geo.txt; }
[ $1 = calcul ] && nice venv/Scripts/python.exe -X utf8 -B refonte/porte6/src/raccord_lumiere.py calcul "fus=$W/refonte/porte6/montage/fus" "dans=$W/$R/ens" "texture=$W/$L/essai/soir2" "geo=$W/$R/geo.npz" "poste=$W/$R/poste" "contact=$W/refonte/porte6/avant_montage/retours6_casquette/texture/CKP_COQUE_COMP.png"
[ $1 = mesure ] && nice venv/Scripts/python.exe -X utf8 -B $R/essaie.py soir2 $R/poste $R/ens 1.2 $2
true
