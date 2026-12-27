# vf.sh <sortie> [ajoute...] : vues de la fente
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIBRE_MO=900 ENGAGE_MO=2500; Q=refonte/retours_copie6/porte; D="H:/TBM 980/TBM 960/TBM projet tempo/$Q/w"; s=$1; shift
nice -n 15 "$PY" -X utf8 -B $Q/w/vp.py "$D/$s" ao0 "$@" "f03=0.12,0.40,-3.08:0.60,0.335,-3.01:0.34::1000x800" "f12=0.32,0.60,-3.62:0.59,0.345,-3.03:0.20::1000x800" "f13=0.32,0.566,-3.62:0.585,0.35,-3.02:0.11::1000x900" > $Q/w/vp_$s.log 2>&1; tail -n 2 $Q/w/vp_$s.log
"$PY" $Q/w/colle.py $Q/w/e_$s.jpg $Q/w/$s/f03.jpg $Q/w/$s/f12.jpg $Q/w/$s/f13.jpg
