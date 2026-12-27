#!/bin/bash
# essai_tout.sh : toute la lumiere, dans lumiere/ seulement (formes de la copie 6)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; L=refonte/retours_copie6/lumiere; W="H:/TBM 980/TBM 960/TBM projet tempo"
LIMITE=300 bash $L/bl_gpu.sh $L/journaux/ecrans.txt "$W/refonte/porte6/src/ensemble_fus.py" ecrans "fus=$W/$L/fus" "sortie_ecrans=$W/$L/fus/ecrans6.npz" || exit 1; grep "ignoree\|^ecrans" $L/journaux/ecrans.txt
LIMITE=900 bash $L/bl_gpu.sh $L/journaux/poste_neuf.txt "$W/$L/lumiere_poste.py" "sortie=$W/$L/ens_poste" "formes=$W/$L/zones" "ecrans=$W/$L/fus/ecrans6.npz" taille=2048 ech=${ECH:-64} || exit 1; grep "terminee" $L/journaux/poste_neuf.txt
LIMITE=900 bash $L/bl_gpu.sh $L/journaux/cuit_essai.txt "$W/refonte/porte6/src/ensemble_fus.py" cuit "fus=$W/$L/fus" "dans=$W/$L/ens" "zones=$W/$L/zones" taille=2048 ech=${ECHF:-128} || exit 1; grep "lumiere" $L/journaux/cuit_essai.txt
nice -n 15 venv/Scripts/python.exe -X utf8 -B $L/pose_essai.py soir final ens_poste
