# planche_vues.sh : les vues de la planche, meme cadrage pour copie 6 (c6_), version refusee (r1_) et version reprise (r2_)
. env_local.sh
Q="taille=1000x800 expo=2.2 grain=1 p08=0.30,0.62,-3.50:0.50,0.42,-2.95:.30 cg=-0.32,0.566,-3.62:0.49,0.44,-3.02:.16 yd=0.32,0.566,-3.62:-0.49,0.44,-3.02:.16 lob=-0.32,0.566,-3.62:0.54,0.49,-2.97:.06 co=0.44,0.60,-3.14:0.525,0.46,-2.99:.12"
S="taille=1000x800 expo=1.7 soleil=3 grain=1 gr=0.30,0.66,-3.42:0.30,0.55,-3.02:.07"
V1=../../porte6/avant_montage/retours6_casquette_v1
py vues.py r2_ neuf=pose.npz tex=texture $Q >/dev/null; py vues.py r2_ neuf=pose.npz tex=texture $S >/dev/null
cp grain/TBM960_DETAIL_CASQUETTE_NORM.png reprise/grain_v2.png; cp reprise/grain_v1.png grain/TBM960_DETAIL_CASQUETTE_NORM.png
py vues.py r1_ neuf=pose_v6.npz tex=$V1/texture $Q >/dev/null; py vues.py r1_ neuf=pose_v6.npz tex=$V1/texture $S >/dev/null
cp reprise/grain_v2.png grain/TBM960_DETAIL_CASQUETTE_NORM.png
py vues.py c6_ $Q >/dev/null; py vues.py c6_ $S >/dev/null; echo VUES FAITES
