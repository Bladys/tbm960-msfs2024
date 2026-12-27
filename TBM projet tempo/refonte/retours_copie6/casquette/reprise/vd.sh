# vd.sh <nom> [npz] [mode] [options] : vues juges des deux bouts, de pres
. env_local.sh; n=reprise/$1; f=${2:-essai.npz}; m=${3:-jeu}
py vues.py ${n}_ neuf=$f mode=$m taille=800x640 expo=2.4 $4 $5 $6 yd=0.32,0.566,-3.62:-0.49,0.44,-3.02:.15 cg=-0.32,0.566,-3.62:0.49,0.44,-3.02:.15 yg=0.32,0.566,-3.62:0.50,0.42,-3.0:.15 pen=0.32,0.70,-3.22:0.52,0.44,-3.0:.18 pd=-0.32,0.70,-3.22:-0.52,0.44,-3.0:.18 co=0.44,0.60,-3.14:0.525,0.46,-2.99:.12 > ${n}.log 2>&1 || tail -3 ${n}.log
py pl.py ${n}.jpg 3 560 ${n}_yd.jpg ${n}_cg.jpg ${n}_yg.jpg ${n}_pen.jpg ${n}_pd.jpg ${n}_co.jpg
