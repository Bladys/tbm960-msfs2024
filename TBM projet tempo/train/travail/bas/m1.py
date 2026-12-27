import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import t31 as T
V = T.Vue("6prd11_f"); g = "COMPAS_BAS"; L = T.LOC[g]; LB = float(np.linalg.norm(np.array(T.K.COMPAS_GENOU_T) - np.array(T.K.COMPAS_BAS_T)))
def px(P, w): P = np.asarray(P, float); return V.proj(g, np.column_stack([P, np.full(len(P), w)]), L)
def inv(U, w):
    P = np.zeros((len(U), 2)) + [-.7, 4.6]; U = np.asarray(U, float)
    for _ in range(40):
        F = px(P, w); J = np.stack([(px(P + d, w) - F) / 1e-3 for d in (np.array([1e-3, 0]), np.array([0, 1e-3]))], 2); P = P + np.einsum("nij,nj->ni", np.linalg.inv(J), U - F)
    return P
print("L", LB)
plat = [(383, 680), (381, 700), (379, 720), (378, 740), (385, 750), (405, 750), (409, 745), (408, 730), (404, 710), (400, 690), (405, 680)]
sil = [(350, 772), (356, 755), (361, 740), (364, 730), (367, 720), (371, 710), (379, 700), (383, 690), (381, 680), (383, 677), (410, 677)]
mur = [(420, 750), (420, 730), (418, 715), (385, 757), (420, 757)]
for n, U in (("plat", plat), ("silhouette", sil), ("mur", mur)):
    for w in (.285, .20, .11, .015, .42):
        print(n, "w", w, [tuple(float(round(q, 3)) for q in p) for p in inv(U, w)])
