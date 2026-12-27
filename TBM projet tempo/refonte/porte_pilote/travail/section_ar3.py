import numpy as np, sys
exec(open("refonte/porte_pilote/travail/section_ar2.py", encoding="utf8").read().split("# lignes relevees")[0])
L = np.array([(640, 185.6), (597, 170), (553, 157), (500, 153), (405, 152.5), (330, 152.5 + 6), (300, 161.5), (260, 163), (230, 167), (205, 174), (180, 180.5), (140, 195), (100, 205), (80, 217)], float); L = L[np.argsort(L[:, 0])]
Eg = np.arange(-3.0, .4, .02)
def e_de(i, d):
    U = px("c980", np.array([pt(i, e, d) for e in Eg]))[0]; g = U[:, 0] - np.interp(U[:, 1], L[:, 0], L[:, 1], left=np.nan, right=np.nan); j = np.nonzero(g[:-1] * g[1:] <= 0)[0]
    return (float(Eg[j[0]] + .02 * g[j[0]] / (g[j[0]] - g[j[0] + 1])), U[j[0]]) if len(j) else (np.nan, (np.nan, np.nan))
print("s    y     (u, v) a -3.4   e de la crete a d -3.2, -3.3, -3.4, -3.5, -3.6   |  notre crete")
for v in np.arange(38, 62.1, 1.0): i = int(np.argmin(abs(s - v))); r = [e_de(i, d) for d in (-3.2, -3.3, -3.4, -3.5, -3.6)]; print("%.0f  y %.1f " % (v, pt(i, -1, -3)[1]), np.round(r[2][1], 0), np.round([q[0] for q in r], 2), " | ", np.round(ech(-3.4)[i], 2))
