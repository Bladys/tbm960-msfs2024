import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fus"))
import numpy as np
try:
    import tolerie as T, cotes_fuselage as F, surface_fuselage as S
except Exception as e: print("ERR", e); raise
print("GARNI", F.GARNI)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fus", "pieces_fus_vitrage.py"), encoding="utf8").read()
# seulement les fonctions pures
import math
ns = dict(np=np, T=T, F=F, S=S, math=math)
i = src.index("CADRE_H = ["); j = src.index("def nappe_boucle"); exec(src[i:j], ns)
for h in ("R3", "R4", "F1", "F2", "R1"):
    c = F.cote(h); k60 = T.Carte(60 * c)
    k, C = ns["bord_interieur"](h); W = T._dehors(C); l = ns["largeur_conge"](h, W); R = C + l[:, None] * W
    Pc = k.point(R, -F.GARNI)                         # bord exterieur du conge
    t = ns["trou_garniture"](k60, h)                  # trou perce dans la garniture
    H = T.serre(T.propre(T.direct(t)), 2.8, 7.0); b = .03; b = min(max(b, .003), .45 * .1)
    Hi = T.decale(H, b)                               # bord de la face vue
    d1 = -F.GARNI + .1
    Pg = k60.point(Hi, d1); Pg0 = k60.point(Hi, -F.GARNI)
    n = k.normale(R)
    # distance de chaque point du bord du conge au segment le plus proche du bord de la garniture
    def dist(P, Q):
        A = Q; B = np.roll(Q, -1, 0); out = []
        for p in P:
            ab = B - A; t = np.clip(((p - A) * ab).sum(1) / (ab * ab).sum(1), 0, 1); q = A + t[:, None] * ab; d = np.linalg.norm(q - p, axis=1); m = d.argmin(); out.append((d[m], q[m] - p))
        return out
    D = dist(Pc, Pg0); D1 = dist(Pc, Pg)
    print(h, "n conge", len(Pc), "n trou", len(H), "ecart max au bord (face -GARNI) %.3f ; (face d1) %.3f" % (max(x[0] for x in D), max(x[0] for x in D1)))
    for i in range(0, len(Pc), 6): print("   x %.2f y %.2f a %.2f  larg %.2f  ecart %.3f, dont le long de la normale %.3f" % (*Pc[i], l[i], D[i][0], D[i][1] @ n[i]))
