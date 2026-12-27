# $PY mesv2.py : mesures de la prise (version courante) et coupe type
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K, pieces6_prise as PR
np.set_printoptions(precision=2,suppress=True,linewidth=200); c=PR.coupe(); print("p",np.degrees(c["p"][[0,2]]),c["p"][[1,3]],"L",c["L"]); C=c["C"][::150]-[c["w1"],0]; print("coupe (t,z)",(C*[-1,1]).tolist())
for k,v in PR.mesures().items(): print(" ",k,v)
m=PR.ebrasement(); nu=PR._ordinaire()[0]; print("triangles",m.nb,"nu",nu.nb,"UV",K.densite(m))
