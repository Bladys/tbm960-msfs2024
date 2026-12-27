. env_local.sh; rm -f fin7.txt
py vues.py vz_ neuf=pose.npz mode=zebre taille=1050x700 p11=-.13,.665,-2.97:.10,.555,-2.93:.50 ar=0.02,.62,-3.30:0.0,.565,-2.95:.30 cote=.22,.66,-3.25:0.02,.55,-2.95:.36 >/dev/null
py vues.py vp_ neuf=pose.npz mode=piece taille=1050x700 k1=0.44,0.60,-3.12:0.530,0.44,-2.975:.17 k2=-0.44,0.60,-3.12:-0.530,0.44,-2.975:.17 >/dev/null
py vues.py vt_ neuf=pose.npz tex=texture grain=1 expo=2.0 taille=1050x700 ar=0.02,.62,-3.30:0.0,.565,-2.95:.30 >/dev/null
py pl.py vf.jpg 3 620 vz_p11.jpg vz_ar.jpg vz_cote.jpg vt_ar.jpg vp_k1.jpg vp_k2.jpg; echo F > fin7.txt
