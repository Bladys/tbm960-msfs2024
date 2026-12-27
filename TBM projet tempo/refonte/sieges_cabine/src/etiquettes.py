# -*- coding: utf-8 -*-
"""Ce que portent les etiquettes de cabine (decalcomanies que mon rendu ne montre pas) : decoupe la planche TBM960_ETIQUETTES a la place de chaque morceau pose dans la cabine."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
O = MOI + "images/"; d = Modele(P + "model/TBM960_FUSELAGE_LOD0.gltf"); j = d.j; L = []
for n, (i, k), ma, X, I in d.morceaux(None):
    if "ETIQUETTE" not in ma.get("name", ""): continue
    p = j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; uv = d.lit(p["TEXCOORD_0"]).astype(float); V = X[I]; U = uv[I]; r = np.round(V.reshape(-1, 3), 5); _, q = np.unique(r, axis=0, return_inverse=True); q = q.reshape(-1, 3); m = q.max() + 1; g = coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), shape=(m, m)); c = connected_components(g, directed=False)[1][q[:, 0]]
    for e in np.unique(c):
        v = V[c == e].reshape(-1, 3); a, b = v.min(0), v.max(0); m3 = (a + b) / 2
        if -6.3 < m3[2] < -3.8 and abs(m3[0]) < .66 and -.45 < m3[1] < .87 and n not in ("PORTE_CABINE_MESH",): L.append((n, ma["name"], a, b, U[c == e].reshape(-1, 2)))
t = next(q for q in j["materials"] if "ETIQUETTE" in q["name"]); im = Image.open(P + "texture/TBM960_ETIQUETTES_ALBD.png").convert("RGBA"); W = im.width; print(len(L), "etiquettes dans la cabine ; planche", im.size); fond = Image.new("RGB", (1500, 60 + 170 * ((len(L) + 5) // 6)), (120, 110, 100)); from PIL import ImageDraw; D = ImageDraw.Draw(fond)
for i, (n, ma, a, b, u) in enumerate(sorted(L, key=lambda e: (e[2][0] > 0, -e[2][2]))):
    x0, y0 = u.min(0) % 1 * W; x1, y1 = x0 + np.ptp(u[:, 0]) * W, y0 + np.ptp(u[:, 1]) * W; z = im.crop((int(x0), int(y0), int(np.ceil(x1)), int(np.ceil(y1)))); f = min(230 / z.width, 120 / z.height); z = z.resize((max(1, int(z.width * f)), max(1, int(z.height * f)))); X0, Y0 = 10 + 248 * (i % 6), 10 + 170 * (i // 6); fond.paste(z, (X0, Y0), z); D.text((X0, Y0 + 125), "%d %s" % (i, n[:26]), fill="yellow"); D.text((X0, Y0 + 138), "x%.2f y%.2f z%.2f" % tuple((a + b) / 2), fill="yellow"); print(i, n, "x %.3f y %.3f z %.3f" % tuple((a + b) / 2), "taille mm", (1e3 * (b - a)).round().tolist(), "px", int(x1 - x0), int(y1 - y0))
fond.save(O + "etiquettes_cabine.png")
