cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; export LIBRE_MO=900 ENGAGE_MO=2500; Q=refonte/retours_copie6/porte; D="H:/TBM 980/TBM 960/TBM projet tempo/$Q"
"$PY" - <<'P'
import numpy as np; D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/r2/"; p=[x for x in np.load(D+"mod.npz",allow_pickle=True)["pieces"] if not x["nom"].endswith("|vitre")]
np.savez(D+"mg.npz",pieces=np.array([x for x in p if not ("PP6_" in x["nom"] and "_D|" in x["nom"])],object)); np.savez(D+"mt.npz",pieces=np.array(p,object))
P
. $Q/r2/vues.inc
C="cache=PORTE_PILOTE_MESH,PORTES_MESH"
K=("pen=0.32,0.566,-3.62:0.60,0.42,-3.10:0.42::1200x850" "bas=0.32,0.566,-3.62:0.56,0.42,-3.09:0.17::1100x850")
mkdir -p $Q/r2/n $Q/r2/ns
nice -n 15 "$PY" -X utf8 -B $Q/w/vp.py "$D/r2/n" ao0 "ajoute=$D/r2/mg.npz,$D/w/div2.npz" "$C" "boite=-0.585,0.015,-3.465,-0.548,0.04,-3.405@COCKPIT_COQUE" "${G[@]}" "${K[@]}" > $Q/r2/n.log 2>&1; tail -1 $Q/r2/n.log
nice -n 15 "$PY" -X utf8 -B $Q/w/vp.py "$D/r2/n" ao0 "ajoute=$D/r2/mt.npz" "$C,CABINE_MESH" "${V[@]}" > $Q/r2/nd.log 2>&1; tail -1 $Q/r2/nd.log
