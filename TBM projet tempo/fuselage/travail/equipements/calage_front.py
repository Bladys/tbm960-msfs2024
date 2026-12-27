# TBM 960 (N330KT en vol, aopa_960_01) et TBM 980 (aopa_980_3) vus de l'avant : cameras calees par le module vitrage (lues seulement), mises au format de mesure.py
import json, numpy as np; from scipy.spatial.transform import Rotation as Rot
J = json.load(open("../vitrage/cam_front2.json"))
for n, wh in (("a960", (5464, 3643)), ("a980", (4000, 2250))):
    v = np.array(J[n]); json.dump(dict(f=float(np.exp(v[0]) * 1000), k1=0.0, w=wh[0], h=wh[1], pos=v[4:7].tolist(), R=Rot.from_rotvec(v[1:4]).as_matrix().tolist()), open("cam_%s.json" % n, "w")); print(n, "f %.0f pos %s" % (np.exp(v[0]) * 1000, np.round(v[4:7], 1)))
