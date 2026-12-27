"""python vise.py <npz> "cx,cy,ca;dx,dy,da;large" u,v ... : faces vues en ces points de l'image (fractions de largeur, depuis le coin haut gauche, image 1200x800)"""
import numpy as np, sys
Z = np.load(sys.argv[1]); P, N, K = Z["P"].astype(float), Z["N"].astype(float), Z["K"]; c, d, l = [np.array([float(x) for x in s.split(",")]) for s in sys.argv[2].split(";")]; l = l[0]; d = d / np.linalg.norm(d)
r = np.cross([0, 1, 0], d); r = r * [1, 1, 1]; r = r / np.linalg.norm(r); 
if len(sys.argv) > 3 and sys.argv[3] == "-": r = -r; sys.argv.pop(3)
h = np.cross(d, r); h = h if h[1] > 0 else -h
E1, E2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; pv = np.cross(-d, E2); de = (E1 * pv).sum(1)
for s in sys.argv[3:]:
    u, v = [float(x) for x in s.split(",")]; o = c + d * l * 70 / 36; g = c + r * (u - .5) * l + h * (.3333 - v) * l; dd = d; D = (o - g) / np.linalg.norm(o - g); pv = np.cross(-D, E2); de = (E1 * pv).sum(1); t = o - P[:, 0]; q = np.cross(t, E1)
    with np.errstate(all="ignore"): a = (t * pv).sum(1) / de; b = (q @ -D) / de; w = (E2 * q).sum(1) / de
    k = np.nonzero((abs(de) > 1e-12) & (a >= 0) & (b >= 0) & (a + b <= 1))[0]; k = k[np.argsort(w[k])][:3]; print(s, np.round(g, 2))
    for i in k: n = np.cross(E1[i], E2[i]); n /= np.linalg.norm(n); print("   ", str(Z["noms"][K[i]]).split("|")[0], round(float(w[i]), 3), np.round(P[i], 3).tolist(), "face", np.round(n, 3).tolist(), "ecarts", np.round(np.degrees(np.arccos(np.clip(N[i] @ n, -1, 1))), 1).tolist())
