# fige les sources, construit la porte, la monte dans la scene d'essai, exporte (tout.sh ; journaux dans corr2)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; B="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6"; cd refonte/porte6; P=src/travail_porte/corr2; F=$P/essai/fige; rm -f $P/fin.txt
cp src/peau.py src/peau_table.npz src/pieces6_cabine.py src/pieces6_mecanisme.py src/pieces6_porte.py src/pieces6_prise.py sortie/cabine_essai.blend sortie/mecanisme_essai.blend $F/
LIMITE=1500 bl "$B/$P/construit.py" > $P/construit.log 2>&1; bl "$B/$P/essai/etat.py" > /dev/null 2>&1; [ -s $P/essai/etat.json ] || "$PY" $P/essai/etat.py
LIMITE=1500 bl "$B/$P/essai/monte.py" > $P/monte.log 2>&1; "$PY" $P/essai/export.py > $P/export.log 2>&1; LIMITE=900 bl "$B/$P/x1.py" "$B/$P/essai/apres.npz" > $P/x1.log 2>&1; echo fini > $P/fin.txt
