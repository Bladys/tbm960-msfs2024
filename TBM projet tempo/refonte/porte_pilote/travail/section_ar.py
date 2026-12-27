# section vraie du montant arriere : pour chaque niveau s, droites (e, d) compatibles avec la crete de la 980 et la silhouette de F-HAHF
import sys, os, json
sys.dont_write_bytecode = True
SF = sys.argv[sys.argv.index("--") + 1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import numpy as np, pieces_fus_porte_pilote as M
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/triangule.py", encoding="utf8").read().split("org = dict")[0])
def pt(s, e, d): q, w, _ = M.au(np.array([float(s)])); return M.K.point(q + e * w, np.array([float(d)]))[0]
CR = dict(c980=[(330, 161), (300, 161.5), (260, 163), (230, 167), (205, 174), (180, 180.5), (140, 195), (100, 205), (80, 217)], cho=[(318, 306), (350, 291), (375, 279), (400, 271), (452, 257), (500, 252), (530, 250)])
def xa(c, s, e, d):
    """pixel (u, v) du point"""
    return px(c, pt(s, e, d))[0][0]
E = np.arange(-2.6, -.3, .05)
for s in (46, 48, 50, 52, 54, 55, 56, 57, 58, 59, 60):
    out = []
    for d in (-3.0, -3.2, -3.4, -3.6, -3.8):
        r = []
        for c in ("c980", "cho"):
            L = np.array(CR[c], float); U = np.array([xa(c, s, e, d) for e in E]); ok = (U[:, 1] >= L[0, 0] if c == "cho" else U[:, 1] <= L[0, 0]) & (U[:, 1] <= L[-1, 0] if c == "cho" else U[:, 1] >= L[-1, 0]); ecart = U[:, 0] - np.interp(U[:, 1], *(L[np.argsort(L[:, 0])].T))
            k = np.nonzero(ok[:-1] & ok[1:] & (ecart[:-1] * ecart[1:] <= 0))[0]; r.append(round(float(E[k[0]] + .05 * ecart[k[0]] / (ecart[k[0]] - ecart[k[0] + 1])), 2) if len(k) else None)
        out.append((d, *r))
    print("s", s, " (d, e d'apres 980, e d'apres F-HAHF) :", out)
print("reperes : crete actuelle"); r0 = lambda s: M.REL(np.array([pt(s, -1.2, -1.5)]))[:, 0]
for s in (46, 50, 54, 56, 58, 60): r = r0(s); print(s, "bord e %.2f a d %.2f, pente %.2f, D %.2f -> crete e %.2f" % (r[5], r[11], r[7], r[10], r[5] - r[7] * (r[11] - r[10])))
