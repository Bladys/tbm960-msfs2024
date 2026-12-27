# -*- coding: utf-8 -*-
"""Apercu rapide des formes des sieges, sans Blender : <python> apercu.py <image> [vues] [k=2] [rang=MI] [aretes=1]"""
import sys, os
T = "H:/TBM 980/TBM 960/TBM projet tempo"; sys.dont_write_bytecode = True; sys.path.insert(0, T + "/refonte/avion/src/fuselage"); sys.path.append(T + "/cockpit_d/zones/sieges/src")
import numpy as np, relief_sieges as RS
from noyau import vue
A = sys.argv[1:]; O = dict(a.split("=", 1) for a in A if "=" in a); K = int(O.get("k", 3)); R = O.get("rang", "MI")
VUES = dict(photo20=((880, 900, 820), (30, 430, 60), 1.75), trois=((560, 760, 900), (40, 330, 230), 1.9), cible=((720, 560, 560), (60, 330, 250), 1.9), face=((60, 700, 1500), (0, 420, 100), 2.4), cote=((1700, 420, 200), (0, 420, 60), 2.3), dessus=((0, 1700, 260), (0, 300, 250), 2.4), dos=((260, 950, -1300), (0, 480, -150), 2.4), epaule=((560, 980, -760), (175, 735, -285), 5.5), epaule2=((620, 900, -240), (175, 735, -285), 5.5), poste=((-420, 1150, -900), (0, 520, -160), 2.3), dessous=((700, 40, 900), (40, 260, 200), 1.9), coin=((430, 520, 760), (170, 300, 380), 2.2), photo03=((-520, 960, 700), (0, 420, 100), 1.8), reins=((250, 700, 620), (20, 430, -30), 2.0))
V = (O.get("vues") or "photo20,cote,face,photo03").split(",")
COUL = {"CUIR": (205, 193, 173), "CUIR_PERFORE": (188, 178, 160), "": (70, 70, 72)}; lots = []; nt = 0
P = RS.nappes_assise(R)[1] + RS.nappes_dossier(R)[1] + RS.nappes_tete(R)[1] + ([RS.nappe_dos(R)[1], RS.nappes_bras()[0]] if R == "MI" else [RS.nappes_bras()[1]])
for p in P:
    if O.get("seul") and not any(p.nom.startswith(x) for x in O["seul"].split(",")): continue
    t, q, f = p.grille(K, K); v = p.F(t, q); n = p.normale(t, q); tri = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); nt += 2 * (len(p.ts) - 1) * (len(p.qs) - 1); lots.append((v, tri, n[tri], COUL[p.grain]))
print("triangles de base", nt)
ims = [vue(lots, *VUES[k][:2], f=VUES[k][2], L=int(O.get("l", 900)), H=int(O.get("h", 900)), sur=1 if K < 4 else 2, aretes=bool(O.get("aretes"))) for k in V]
from PIL import Image
c = min(len(ims), 2); W, H = ims[0].size; r = (len(ims) + c - 1) // c; S = Image.new("RGB", (c * W, r * H))
for i, m in enumerate(ims): S.paste(m, (i % c * W, i // c * H))
S.save(A[0]); print(A[0], S.size)
