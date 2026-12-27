# -*- coding: utf-8 -*-
"""rayon.py nom=ox,oy,oa,cx,cy,ca[,pas,n] ... : ce que traverse un regard (coque, voisins, exterieur, porte refaite) ; avec pas et n, balaie en travers de l'axe horizontal"""
from jours import *
M = []; Z = np.load("nappes.npz"); I = json.loads(bytes(Z["info"]).decode())
for k, n in enumerate(I):
    if "%d_b_v" % k in Z.files and n["noeud"] != "COQ_ARRIERE_PROVISOIRE": q = Z["%d_b_q" % k]; v = Z["%d_b_v" % k]; M.append(("coque/" + n["ile"], v[np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])]))
V = np.load("voisins.npz")
for z in sorted({c.split("|")[0] for c in V.files}): v, t, n = (V[z + "|" + c] for c in "vtn"); M += [(z + "/" + a, v[t[n == a]]) for a in set(n)]
for e in exterieur(): M.append(("ext/" + e[3], e[0][e[1]]))
P = np.load("porte_refonte.npz"); M += [("porte/" + k[:-2], P[k][P[k[:-1] + "t"]]) for k in P.files if k.endswith("|v")]
def tire(o, d):
    d = d / np.linalg.norm(d); H = []
    for nom, T in M:
        e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; p = np.cross(d, e2); det = (e1 * p).sum(1); g = abs(det) > 1e-12; D = np.where(g, det, 1); s = o - T[:, 0]; u = (s * p).sum(1) / D; q = np.cross(s, e1); w = (q @ d) / D; t = (e2 * q).sum(1) / D; ok = g & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 1); H += [(x, nom, "face" if dd > 0 else "dos") for x, dd in zip(t[ok], det[ok])]
    return sorted(H), d
if "pix" in sys.argv:      # pix=ox,oy,oa,vx,vy,va,g,L,H,px,py[,px,py...] : regard au pixel d une vue
    pass
for a in sys.argv[1:]:
    if a == "pix": continue
    if a.startswith("pix="):
        c = [float(x) for x in a[4:].split(",")]; K = camera(c[:3], c[3:6], c[6]); L, H_ = c[7:9]; o = np.array(c[:3]); av, r = K[3:6], K[6:9]; h = np.cross(r, av)
        for x, y in zip(c[9::2], c[10::2]): H, d = tire(o, av + r * ((x + .5) / L * 2 - 1) * c[6] * L / H_ + h * (1 - (y + .5) / H_ * 2) * c[6]); print((x, y), " | ".join("%s %s %s" % (m, f, (o + d * q).round(2).tolist()) for q, m, f in H[:5]))
        continue
    nom, c = a.split("="); c = [float(x) for x in c.split(",")]; o, b = np.array(c[:3]), np.array(c[3:6]); pas, n = (c[6], int(c[7])) if len(c) > 6 else (0, 1); t = np.cross(b - o, (0, 1, 0)); t /= np.linalg.norm(t)
    for i in range(n): H, d = tire(o, b + t * pas * (i - n // 2) - o); print(nom, i - n // 2, " | ".join("%s %s %s" % (m, f, (o + d * x).round(2).tolist()) for x, m, f in H[:5]))
