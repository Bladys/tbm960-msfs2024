. env_local.sh; N=$1; C="neuf=pose.npz tex=texture grain=1 expo=1.8"
py vues.py ${N}_ $C taille=1000x1000 p08=0.30,0.62,-3.50:0.50,0.42,-2.95:.33 b=0.42,0.44,-3.25:0.555,0.33,-2.89:.24 d08=-0.30,0.62,-3.50:-0.50,0.42,-2.95:.33 >/dev/null
py vues.py ${N}s_ $C soleil=3 taille=1000x575 p11=-.13,.665,-2.97:.10,.555,-2.93:.50 >/dev/null
