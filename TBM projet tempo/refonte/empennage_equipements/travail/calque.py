# -*- coding: utf-8 -*-
"""calque.py <pieces.npz> <vue> <x0,y0,x1,y1 en fractions de la photo> <sortie.png> piece:couleur ... [plan=a,a,a] : contours vus de nos pieces poses sur une photo calee, a cote de la photo nue"""
import sys, json, numpy as np; sys.dont_write_bytecode = True
from PIL import Image, ImageDraw
SF = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/avion/src/fuselage"; T = "H:/TBM 980/TBM 960/TBM projet tempo/fuselage/vues_fus/"; PH = json.load(open(SF + "/photos_fus.json", encoding="utf-8"))
a = [x for x in sys.argv[1:] if "=" not in x]; O = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); Z = np.load(a[0]); P, K, noms = Z["P"].astype(float), Z["K"], [str(x).split("|")[0] for x in Z["noms"]]; v = a[1]; q = PH["vues"][v]; c = PH["cameras"][q["photo"]]; im = Image.open(T + v + ".jpg").convert("RGB"); W, H = im.size; k = W / q["w"]


def proj(X):
    X = (np.asarray(X, float) - np.array(c["pos"])) @ np.array(c["R"]).T; x, y = X[..., 0] / X[..., 2], X[..., 1] / X[..., 2]; r = 1 + c["k1"] * (x * x + y * y); return np.stack([(c["w"] / 2 + c["f"] * x * r - q["x0"]) * k, (c["h"] / 2 + c["f"] * y * r - q["y0"]) * k], -1)


b = [float(t) for t in a[2].split(",")]; box = [int(b[0] * W), int(b[1] * H), int(b[2] * W), int(b[3] * H)]; z = float(O.get("zoom", 1000 / (box[2] - box[0]))); g = im.crop(box).resize((int((box[2] - box[0]) * z), int((box[3] - box[1]) * z)), Image.LANCZOS); g2 = g.copy(); d = ImageDraw.Draw(g2); f = lambda X: (proj(X) - box[:2]) * z
for s in a[4:]:
    n, col = s.split(":"); t = P[np.isin(K, [i for i, x in enumerate(noms) if x == n])]; N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); vu = (N * (np.array(c["pos"]) - t.mean(1))).sum(1) > 0; E = {}
    for i, tr in enumerate(t):
        for j in range(3): A, B = tr[j], tr[(j + 1) % 3]; e = tuple(sorted((tuple(np.round(A, 3)), tuple(np.round(B, 3))))); E.setdefault(e, []).append(i)
    Nn = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-20)
    for e, l in E.items():
        if not any(vu[i] for i in l): continue
        if len(l) == 1 or (vu[l[0]] != vu[l[1]]) or Nn[l[0]] @ Nn[l[1]] < .85: w = f(np.array(e)); d.line([tuple(w[0]), tuple(w[1])], fill=col, width=1)
if "ligne" in O:
    for s in O["ligne"].split("/"): n, col = s.split(":"); L = np.load(n); w = f(L); d.line([tuple(t) for t in w], fill=col, width=1)
h = Image.new("RGB", (g.size[0] * (1 if g.size[0] > g.size[1] * 1.2 else 2) + 6, g.size[1] * (2 if g.size[0] > g.size[1] * 1.2 else 1) + 6), "white"); h.paste(g, (0, 0)); h.paste(g2, (0, g.size[1] + 6) if g.size[0] > g.size[1] * 1.2 else (g.size[0] + 6, 0)); h.save(a[3]); print(a[3], h.size)
