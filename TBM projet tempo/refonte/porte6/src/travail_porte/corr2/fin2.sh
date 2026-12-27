cd "/h/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_porte/corr2"; . "/h/TBM 980/TBM 960/TBM projet tempo/refonte/env.sh"; C="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_porte/corr2"; rm -f fin2.txt
LIMITE=1500 bl "$C/essai/mes.py" > mes.log 2>&1 & 
HABILLE=1 "$PY" essai/vues.py apres jeu 900 rod pied pied2 voy1 voy4 palon porte_bas 16 17 20 21 coin_av > vues.log 2>&1; wait; echo fini > fin2.txt
