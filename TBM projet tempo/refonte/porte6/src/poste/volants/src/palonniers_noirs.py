# -*- coding: utf-8 -*-
"""palonniers_noirs.py (sans Blender) : M5 de l'examen. Reprend les passes deja cuites (../cuisson, copie de cockpit_d/zones/volants/travail/cuisson), change la couleur, l'usure, la rugosite et le metal des finitions des palonniers, puis recompose les trois cartes par cuire._finit. Formes, stries cuites et volants inchanges.
Les memes valeurs sont ecrites dans src/construit.py (copie) : une reconstruction complete de la zone donnerait le meme noir."""
import json, os, re, shutil, sys
import numpy as np
from PIL import Image
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; Z = T + "refonte/porte6/src/poste/volants/"; C = Z + "cuisson/"; O = T + "cockpit_d/zones/volants/travail/cuisson/"; sys.path.insert(0, T + "cockpit_d/socle")
#            couleur        rugosite  metal   usure (couleur, force)   salete
NEUF = dict(palonnier=((30, 30, 31), .80, 0, ((54, 54, 55), .40), .22), palonnier_strie=((32, 32, 33), .78, 0, ((56, 56, 57), .40), .20), palonnier_arete=((42, 42, 43), .72, 0, ((60, 60, 61), .40), .14), palonnier_frotte=((26, 26, 27), .70, 0, ((50, 50, 51), .25), .20), palonnier_frotte2=((24, 24, 25), .66, 0, ((50, 50, 51), .25), .18), metal_palonnier=((38, 38, 40), .60, 0, ((84, 84, 86), .25), .25), alu_poignee=((74, 75, 77), .50, 1, ((120, 120, 121), .25), .20))
lin = lambda x: np.where(np.asarray(x, float) / 255 <= .04045, np.asarray(x, float) / 255 / 12.92, ((np.asarray(x, float) / 255 + .055) / 1.055) ** 2.4)
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055) * 255
j = json.load(open(O + "cuisson.json")); fin = j["finitions"]; A = {k: list(v) for k, v in j["F"].items()}
for q in range(4):
    N = np.asarray(Image.open(O + "NUM_%d.png" % q).convert("RGB"))[..., 0]; K = np.array(Image.open(O + "COULEUR_%d.png" % q).convert("RGB")); R = np.array(Image.open(O + "ORM_%d.png" % q).convert("RGB")); n = 0
    for k, (c, r, m, u, s) in NEUF.items():
        if k not in fin: continue
        e = N == fin[k]; n += int(e.sum())
        if not e.any(): continue
        K[e] = np.clip(srgb(lin(K[e]) * lin(c) / lin(A[k][0])) + .5, 0, 255).astype(np.uint8); R[e, 1] = np.clip(R[e, 1] + (r - A[k][1]) * 255 + .5, 0, 255).astype(np.uint8); R[e, 2] = 255 * m
    Image.fromarray(K).save(C + "COULEUR_%d.png" % q); Image.fromarray(R).save(C + "ORM_%d.png" % q); print("quart", q, "pixels changes", n, "orm moyen", R.reshape(-1, 3).mean(0).round(1))
for k, (c, r, m, u, s) in NEUF.items():
    if k in j["F"]: j["F"][k][0], j["F"][k][1], j["F"][k][2], j["F"][k][5], j["F"][k][6] = list(c), r, m, [list(u[0]), u[1]], s
j["sortie"] = Z + "sortie/texture"; json.dump(j, open(C + "cuisson.json", "w")); import cuire; cuire._finit(C)
f = Z + "src/construit.py"; s = open(T + "cockpit_d/zones/volants/src/construit.py", encoding="utf-8").read()
for k, (c, r, m, u, sa) in NEUF.items():
    s, n = re.subn(r'(MA\.ajoute\("%s", )\([^)]*\), [\d.]+(, met=1)?((?:, v[cr]=[\d.]+)*), usure=\(\([^)]*\), [\d.]+\), sale=[\d.]+' % k, lambda x: "%s%s, %s%s%s, usure=(%s, %s), sale=%s" % (x.group(1), c, r, ", met=1" if m else "", x.group(3), u[0], u[1], sa), s); print(k, "reglage reecrit" if n == 1 else "!! %d" % n)
open(f, "w", encoding="utf-8", newline="\n").write(s)
