"""cameras des images exterieures de la video, dans le repere des captures propres (video/<nom>.jpg)"""
import json, numpy as np
from scipy.spatial.transform import Rotation as Rot
Q = json.load(open("droit_cam3.json")); q = np.load("face_cam.npy"); C = {}
CR = dict(e1=(1560, 340, 2280, 1820), d2=(1400, 900, 1560, 1260), d4=(0, 900, 1300, 1050), d1=(1700, 850, 1622, 1310))
for n, (x, y, w, h) in CR.items():
    v = np.array(Q[n]) if n in Q else q; k = min(1560 / w, 1260 / h) * 1157 / 1574; C[n] = dict(R=Rot.from_rotvec(v[1:4]).as_matrix().tolist(), C=v[4:7].tolist(), f=float(np.exp(v[0]) * 1000 * k), cx=float((1920 - x) * k), cy=float((1080 - y) * k), taille=[float(min(w * k, 1157)), float(min(h * k, 943))], k1=0.0)
json.dump(C, open("cams_ext.json", "w")); print({n: (round(c["f"]), [round(t) for t in c["taille"]]) for n, c in C.items()})
