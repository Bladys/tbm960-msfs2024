# fente du pene arriere : ses quatre coins vus sur trois photos calees -> points H ; section du montant arriere
import numpy as np, json
O = "H:/TBM 980/TBM 960/TBM projet tempo/fuselage/travail/porte_pilote/outils/"
CAM = {}
for c in ("c980", "cho", "cdh"):
    z = np.load(O + c + ".npz"); CAM[c] = (z["R"], z["pos"], float(z["f"]), float(z["cx"]), float(z["cy"]))
def px(c, P): R, o, f, cx, cy = CAM[c]; X = (np.atleast_2d(P) - o) @ R.T; return np.stack([cx + f * X[:, 0] / X[:, 2], cy + f * X[:, 1] / X[:, 2]], 1), f / X[:, 2]
def rayon(c, u, v): R, o, f, cx, cy = CAM[c]; d = np.array([(u - cx) / f, (v - cy) / f, 1.0]) @ R; return o, d / np.linalg.norm(d)
def tri(L):
    A = np.zeros((3, 3)); b = np.zeros(3)
    for c, u, v in L: o, d = rayon(c, u, v); Q = np.eye(3) - np.outer(d, d); A += Q; b += Q @ o
    return np.linalg.solve(A, b)
org = dict(c980=(120, 60, 5), cho=(90, 140, 3.2), cdh=(130, 160, 4)); pt = lambda c, x, y: (c, org[c][0] + x / org[c][2], org[c][1] + y / org[c][2])
COINS = dict(hg=((88, 560), (425, 718), (490, 735)), hd=((252, 592), (557, 750), (608, 775)), bd=((185, 965), (482, 1003), (525, 1008)), bg=((22, 940), (370, 968), (425, 982)))
M = np.array(json.load(open("refonte/porte_pilote/travail/ar_courbes.json"))["rep x"]); X = (M[1] - M[0]) * 2; My = np.array(json.load(open("refonte/porte_pilote/travail/ar_courbes.json"))["rep y"]); Y = (My[1] - My[0]) * 2; Z = np.cross(X, Y); o0 = M[0]
print("notre fente : centre", np.round(o0, 2), "x", np.round(X, 3), "y", np.round(Y, 3), "z", np.round(Z, 3)); PT = {}
for n, L in COINS.items():
    obs = [pt(c, *q) for c, q in zip(("c980", "cho", "cdh"), L)]; P = tri(obs); PT[n] = P; e = [np.round(np.linalg.norm(px(c, P)[0][0] - (u, v)), 1) for c, u, v in obs]; q = P - o0; print(n, "H", np.round(P, 2), "ecarts px", e, " dans notre repere (long, large, haut)", np.round([q @ X, q @ Y, q @ Z], 2))
    for a, b in ((0, 1), (0, 2), (1, 2)): Q = tri([obs[a], obs[b]]); q = Q - o0; print("     paire", obs[a][0], obs[b][0], np.round([q @ X, q @ Y, q @ Z], 2))
c = sum(PT.values()) / 4; q = c - o0; print("centre vrai dans notre repere :", np.round([q @ X, q @ Y, q @ Z], 3), " long", np.round([np.linalg.norm(PT["hg"] - PT["bg"]), np.linalg.norm(PT["hd"] - PT["bd"])], 2), " large", np.round([np.linalg.norm(PT["hg"] - PT["hd"]), np.linalg.norm(PT["bg"] - PT["bd"])], 2))
n = np.cross(PT["hd"] - PT["hg"], PT["bg"] - PT["hg"]); n /= np.linalg.norm(n); print("normale vraie", np.round(n, 3), " angle avec la notre %.1f" % np.degrees(np.arccos(abs(n @ Z))))
