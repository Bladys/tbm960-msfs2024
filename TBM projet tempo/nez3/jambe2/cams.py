# -*- coding: utf-8 -*-
"""Ajoute a mes copies de cameras.json et vues.json les cameras laterales calees par le contradicteur : video de 2025 (ndnrym), N330KT, N960DH."""
import sys, json, os
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; C = W + "/relecture_nez/train_contre/"; J = W + "/nez3/jambe2/"
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from PIL import Image
cams, vues = json.load(open(W + "/nez3/reuni/cameras.json")) if os.path.exists(W + "/nez3/reuni/cameras.json") else json.load(open(J + "cameras.json")), json.load(open(J + "vues.json"))
q = np.load(C + "sr_cam6.npy")[1]; R = Rot.from_rotvec(q[1:4]).as_matrix(); f = float(np.exp(q[0]) * 1000); s = 3.54
cams["nd"] = dict(f=f * s, c=[(float(q[9]) - 920) * s + 503, (float(q[10]) - 178.4) * s + 366], R=R.tolist(), t=(-R @ q[4:7]).tolist(), braquage=float(q[7] * 10), compression=float(q[8]))
nd = Image.open(W + "/train/photos/ndnrym.jpg"); print("ndnrym", nd.size, cams["nd"]["f"], cams["nd"]["c"], cams["nd"]["braquage"], cams["nd"]["compression"])
F = "photos/ndnrym.jpg"
for n, (x, y, w) in dict(nd_tout=(350, 0, 860), nd_index=(400, 130, 260), nd_boite=(480, 60, 320), nd_piv=(420, 290, 170), nd_piv2=(340, 610, 190), nd_coude=(870, 60, 200), nd_haut=(430, 40, 560)).items(): vues[n] = dict(photo="nd", x0=x, y0=y, w=w, fichier=F)
sys.argv = ["x"]; sys.path.insert(0, C)
sys.path.insert(0, W + "/final/src")
os.chdir(C)
from cale import cale, TA
for ph, L in (("n330kt", dict(kt_haut=(1750, 2820, 330), kt_coude=(1900, 2850, 110), kt_index=(1780, 2850, 130))), ("n960dh", dict(dh_haut=(990, 1545, 160), dh_coude=(1065, 1555, 60)))):
    v, b, co = cale(ph); w, h = TA[ph]; Rv = Rot.from_rotvec(v[1:4]).as_matrix(); f = float(np.exp(v[0]) * 1000)
    x, y, l = L[ph[1:] == "330kt" and "kt_haut" or "dh_haut"]; u = np.array([x + l / 2 - w / 2, y + l * .4 - h / 2]) / f; r2 = float((u ** 2).sum()); k = 1 + v[7] * r2                      # distorsion ramenee a une echelle et un decalage locaux
    # autour de u0 : u' = u0 k(u0) + (u - u0) (k + 2 v7 u0 u0^T) ~ echelle moyenne
    m = k + v[7] * r2; c = np.array([w / 2, h / 2]) + f * (u * k / (1 + 0) - u * m); u0 = u / k; c = np.array([w / 2, h / 2]) + f * u - f * m * u0
    cams[ph] = dict(f=f * m, c=c.tolist(), R=Rv.tolist(), t=(-Rv @ v[4:7]).tolist(), braquage=float(b), compression=float(co))
    for n, (x, y, w_) in L.items(): vues[n] = dict(photo=ph, x0=x, y0=y, w=w_, fichier="../fuselage/pointage/photos/%s.jpg" % ph)
json.dump(cams, open(J + "cameras.json", "w"), indent=1); json.dump(vues, open(J + "vues.json", "w"), indent=1); print(list(cams), len(vues))
