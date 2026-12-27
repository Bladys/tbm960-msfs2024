# section vraie du montant arriere, sans Blender : modele local (e, d) tire de ar_courbes.json
import numpy as np, json, sys
sys.argv = [sys.argv[0]]
exec(open("refonte/porte_pilote/travail/triangule.py", encoding="utf8").read().split("org = dict")[0])
C = {k: np.array(v) for k, v in json.load(open("refonte/porte_pilote/travail/ar_courbes.json")).items()}; s = np.arange(36.0, 66.01, .5)
W = (C["crete d-2.8"] - C["face d-2.8 +.3"]) / .3                                    # vers e positif
E = {}
for l in open("refonte/porte_pilote/travail/courbes_ar.log"):
    p = l.split()
    if len(p) == 6 and p[0].replace(".", "").isdigit(): pass
# e du chant : table lue dans le journal (d -1, -2, -3), interpolee
T_ = []
for l in open("refonte/porte_pilote/travail/courbes_ar.log"):
    if l[:4].replace(".", "").strip().isdigit() and "[" in l and "cadre" not in l: a = l.replace("[", " ").replace("]", " ").replace(",", " ").split(); T_.append([float(v) for v in a[:6]])
T_ = np.array(T_); ech = lambda d: np.interp(s, T_[:, 0], T_[:, 2] + (T_[:, 3] - T_[:, 2]) * (-2 - d))
N = (C["crete d-3.1"] - C["crete d-2.6"] - (ech(-3.1) - ech(-2.6))[:, None] * W) / -.5; P0 = C["crete d-2.8"] - ech(-2.8)[:, None] * W + 2.8 * N
print("controle : |W| %.3f |N| %.3f, peau %.3f in, chant d-1 %.3f in" % (np.linalg.norm(W, axis=1).mean(), np.linalg.norm(N, axis=1).mean(), np.linalg.norm(P0 - C["peau e0"], axis=1).max(), np.linalg.norm(P0 + ech(-1)[:, None] * W - N - C["chant d-1.0"], axis=1).max()))
def pt(i, e, d): return P0[i] + e * W[i] + d * N[i]
# lignes relevees : crete sur la 980 (v, u) ; bord vu contre le jour sur F-HAHF (v, u)
CR = dict(c980=[(330, 161), (300, 161.5), (260, 163), (230, 167), (205, 174), (180, 180.5), (140, 195), (100, 205), (80, 217)], cho=[(318, 306), (350, 291), (375, 279), (400, 271), (452, 257), (500, 252), (530, 250)])
Eg = np.arange(-2.6, -.2, .02)
def e_de(c, i, d):
    U = px(c, np.array([pt(i, e, d) for e in Eg]))[0]; L = np.array(sorted(CR[c]), float); k = np.interp(U[:, 1], L[:, 0], L[:, 1], left=np.nan, right=np.nan); g = U[:, 0] - k; j = np.nonzero(g[:-1] * g[1:] <= 0)[0]
    return float(Eg[j[0]] + .02 * g[j[0]] / (g[j[0]] - g[j[0] + 1])) if len(j) else np.nan
print("s     e de la crete 980 a d -2.8 -3.0 -3.2 -3.4 -3.6 | e du bord F-HAHF aux memes d")
for v in np.arange(46, 62.1, 1.0): i = int(np.argmin(abs(s - v))); print("%.0f  " % v, np.round([e_de("c980", i, d) for d in (-2.8, -3.0, -3.2, -3.4, -3.6)], 2), np.round([e_de("cho", i, d) for d in (-2.8, -3.0, -3.2, -3.4, -3.6)], 2))
# rayons des quatre coins et du voyant sur le plan median du montant : (s, e, d) le long du rayon
org = dict(c980=(120, 60, 5), cho=(90, 140, 3.2), cdh=(130, 160, 4)); im = lambda c, x, y: (c, org[c][0] + x / org[c][2], org[c][1] + y / org[c][2])
def sed(P):
    b = min(range(len(s)), key=lambda i: abs((P - P0[i]) @ np.cross(W[i], N[i]))); A = np.stack([W[b], N[b]], 1); x = np.linalg.lstsq(A, P - P0[b], rcond=None)[0]; return s[b], x[0], x[1]
PTS = {"hg": ((88, 560), (425, 718), (490, 735)), "hd": ((252, 592), (557, 750), (608, 775)), "bd": ((185, 965), (482, 1003), (525, 1008)), "bg": ((22, 940), (370, 968), (425, 982))}
for n, L in PTS.items():
    for c, q in zip(("c980", "cho", "cdh"), L):
        o, d = rayon(*im(c, *q)); r = [sed(o + t * d) for t in np.arange(np.linalg.norm(P0[40] - o) - 6, np.linalg.norm(P0[40] - o) + 6, .1)]; r = [v for v in r if -3.5 < v[2] < -1.2]; print("coin", n, c, " (s, e, d) :", [tuple(np.round(v, 2).tolist()) for v in r[::max(1, len(r) // 6)]])
o, d = rayon(*im("c980", 328, 655)); r = [sed(o + t * d) for t in np.arange(np.linalg.norm(P0[40] - o) - 6, np.linalg.norm(P0[40] - o) + 6, .1)]; r = [v for v in r if -4.0 < v[2] < -2.0]; print("voyant c980 (s, e, d) :", [tuple(np.round(v, 2).tolist()) for v in r[::max(1, len(r) // 8)]])
