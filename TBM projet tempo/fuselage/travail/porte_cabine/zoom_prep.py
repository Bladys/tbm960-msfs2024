# zoom_prep.py nom=photo:x0,y0,w,h:W[:etat] ... -> cadres.json ; decoupe la photo au meme format (vues/p_<nom>.png)
import sys, json, numpy as np
from cq import *
from faisceau import Rot, TAILLE
J = []; G = 1.0
for a in sys.argv[1:]:
    if a.startswith("gamma="): G = float(a[6:]); continue
    n, r = a.split("=", 1); r = r.split(":"); ph = r[0]; x0, y0, w, h = [float(v) for v in r[1].split(",")]; Wd = int(r[2]); et = r[3].replace("/", ":") if len(r) > 3 else ("cabine:1" if ph in ("fhahf651", "n960dh") else ""); q = CQ.CAM[ph]; T_ = TAILLE[ph]; f = float(np.exp(q[0]) * 1000); m = np.array([[x0 + w / 2, y0 + h / 2]]); d = (m[0] - np.array(T_[:2]) / 2) / f; u = d.copy()
    for _ in range(12): u = d / (1 + q[7] * (u ** 2).sum())
    o, D = CQ.rayon(ph, m); ce = o + D[0] * np.dot(np.array([18.0, 8, -218]) - o, D[0]); J.append(dict(ph=ph,nom=n, etat=et, cadre=[x0, y0, w, h], W=Wd, f=f * float(1 + q[7] * (u ** 2).sum()), cx=T_[0] / 2, cy=T_[1] / 2, R=Rot.from_rotvec(q[1:4]).as_matrix().tolist(), pos=[float(v) for v in q[4:7]], centre=ce.tolist(), large=w / f * np.linalg.norm(ce - o)))
    im = Image.open(W + "pointage/photos/" + ph + ".jpg").convert("RGB").crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((Wd, int(round(Wd * h / w))), Image.LANCZOS)
    if G != 1: im = im.point([int(255 * (i / 255) ** (1 / G)) for i in range(256)] * 3)
    im.save(W + "travail/porte_cabine/vues/p_%s.png" % n)
json.dump(J, open(W + "travail/porte_cabine/cadres.json", "w")); print(len(J), "cadres")
