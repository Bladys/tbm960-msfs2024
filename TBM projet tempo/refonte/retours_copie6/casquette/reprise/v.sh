# v.sh <nom> [npz] [mode] : quatre vues juges du bout gauche
. env_local.sh; n=reprise/$1; f=${2:-essai.npz}; m=${3:-jeu}
py vues.py ${n}_ neuf=$f mode=$m taille=760x640 expo=2.4 cg=-0.32,0.566,-3.62:0.47,0.44,-3.02:.17 yg=0.32,0.566,-3.62:0.50,0.42,-3.0:.17 pen=0.32,0.70,-3.22:0.52,0.42,-3.0:.24 p08=0.30,0.62,-3.50:0.50,0.42,-2.98:.17 $4 > ${n}.log 2>&1 || tail -3 ${n}.log
py pl.py ${n}.jpg 2 600 ${n}_cg.jpg ${n}_yg.jpg ${n}_pen.jpg ${n}_p08.jpg
