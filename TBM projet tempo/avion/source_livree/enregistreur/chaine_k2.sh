# commandes et demarrage, puis deux atterrissages, avec les reglages charges
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur"; date +%H:%M:%S; timeout 400 ./Ordres.exe ordres_poste.txt | cut -c1-190
ESSAIS="att71 att62" ATT71="frein=.5 arrondi=21 poser=170" ATT62="frein=.8 arrondi=21 poser=170" bash sol_complet.sh
