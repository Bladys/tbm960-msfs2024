# v.sh <sortie> <vues...> : garniture neuve (tf.npz) dans l'avion assemble ; NOIRS variables : MODE
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; export LIBRE_MO=900 ENGAGE_MO=2500; Q=refonte/retours_copie6/porte; D="H:/TBM 980/TBM 960/TBM projet tempo/$Q"; s=$1; shift; mkdir -p $Q/r2/$s
"$PY" - <<'P'
import numpy as np; D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/"
p=[x for x in np.load(D+"w/mod.npz",allow_pickle=True)["pieces"] if not x["nom"].endswith("|vitre") and "PP_GARNITURE_HAUT" not in x["nom"] and "PP6_MONTANT_D" not in x["nom"]]
np.savez(D+"r2/reste.npz",pieces=np.array(p,object)); np.savez(D+"r2/reste_g.npz",pieces=np.array([x for x in p if not ("PP6_" in x["nom"] and "_D|" in x["nom"])],object))
z=np.load(D+"r2/tf.npz",allow_pickle=True)["pieces"]; np.savez(D+"r2/tfg.npz",pieces=np.array([x for x in z if x["nom"][0]=="G"],object))
P
if [ "$COTE" = D ]; then aj="$D/r2/reste.npz,$D/r2/tf.npz"; ca="cache=PORTE_PILOTE_MESH,PORTES_MESH,CABINE_MESH"; else aj="$D/r2/reste_g.npz,$D/r2/tfg.npz"; ca="cache=PORTE_PILOTE_MESH,PORTES_MESH"; fi
time nice -n 15 "$PY" -X utf8 -B $Q/w/vp.py "$D/r2/$s" ao0 "ajoute=$aj" "$ca" "$@" > $Q/r2/$s.log 2>&1; tail -n 3 $Q/r2/$s.log
