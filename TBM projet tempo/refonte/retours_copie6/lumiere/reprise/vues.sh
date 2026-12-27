#!/bin/bash
# vues.sh <essai> : les vues de la planche et de controle, meme cadrage que l'equipe
cd "/h/TBM 980/TBM 960/TBM projet tempo"; L=refonte/retours_copie6/lumiere; e=$1
bash $L/ciel.sh $e pied_d=0.0,0.6,-3.5:-0.55,0.05,-2.6:.8 pied_g=-0.05,0.6,-3.5:0.6,0.0,-2.7:.8 ceint=-0.05,0.75,-3.4:-0.38,0.0,-3.75:.7 plaf=0.05,0.35,-3.5:-0.45,0.95,-3.85:.9 hmont=0.32,0.566,-3.62:0.06,0.79,-3.0:.25 pbhaut=.30,.57,-3.62:.05,.85,-3.00:.80 sol=.02,.55,-4.45:0,-.4,-3.70:.55 dos=.02,.75,-4.55:.0,.10,-3.55:.70 pilote=0.32,0.566,-3.62:0.1,0.35,-2.7:1.0
c() { ESSAI="$X" nice -n 15 venv/Scripts/python.exe -X utf8 -B refonte/porte6/canaux.py $L/vues/$1_$e "($2)" "($3)" $4 > /dev/null; rm -f $L/vues/$1_${e}_{id.npz,nor.png,inv.png}; }
X=; [ $e = copie6 ] || for x in $L/essai/$e/*_COMP.png; do X="$X;$(basename $x)=$x"; done; X="${X#;}"; export OPENBLAS_NUM_THREADS=2
c pied_d 0.0,0.6,-3.5 -0.55,0.05,-2.6 .8; c pied_g -0.05,0.6,-3.5 0.6,0.0,-2.7 .8; c ceint -0.05,0.75,-3.4 -0.38,0.0,-3.75 .7; c plaf 0.05,0.35,-3.5 -0.45,0.95,-3.85 .9; c pbhaut .30,.57,-3.62 .05,.85,-3.00 .80; c sol .02,.55,-4.45 0,-.4,-3.70 .55; c dos .02,.75,-4.55 .0,.10,-3.55 .70; echo "fini $e"
