. env_local.sh; rm -f fin.txt; py maille.py > maille.log 2>&1 && py habille.py > hab.log 2>&1 && py uvc.py > uvc.log 2>&1
C="neuf=pose.npz"; J="taille=1000x800 j1=0.44,0.50,-3.16:0.545,0.44,-2.96:.42 j2=-0.44,0.50,-3.16:-0.545,0.44,-2.96:.42 j3=0.44,0.60,-3.12:0.55,0.47,-2.98:.50 j4=0.47,0.40,-3.10:0.565,0.31,-2.90:.30"
py vues.py j_ $C tex=texture grain=1 expo=2.2 $J >/dev/null; py vues.py jd_ $C mode=piece $J > /dev/null; py pl.py j.jpg 4 560 j_j1.jpg j_j2.jpg j_j3.jpg j_j4.jpg jd_j1.jpg jd_j2.jpg jd_j3.jpg jd_j4.jpg; echo FIN > fin.txt
