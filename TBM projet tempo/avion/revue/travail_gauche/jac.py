import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
S = Scene(("FUSELAGE",))
def jac(p, r=2.5, mat="TBM960_FUSELAGE_AR", W=4096):
    c = S.V[S.F].mean(1); k = np.nonzero((np.linalg.norm(c - np.array(p), axis=1) < r) & np.array([S.tex[m][6] == mat for m in range(len(S.mats))])[S.mat])[0]
    A = []
    for t in k:
        v, u = S.V[S.F[t]], S.U[S.F[t]] * W; d = np.stack([u[1] - u[0], u[2] - u[0]]); D = np.linalg.det(d)
        if abs(D) < 4: continue
        J = np.linalg.solve(d, np.stack([v[1] - v[0], v[2] - v[0]])); lu, lv = np.linalg.norm(J[0]), np.linalg.norm(J[1]); A.append((abs(D), lu, lv, np.degrees(np.arccos(np.clip(J[0] @ J[1] / lu / lv, -1, 1))), *J[0] / lu, *J[1] / lv))
    A = np.array(A); return A[np.argsort(-A[:, 0])][:3] if len(A) else A
for n, p, m in (("filet AR a-296", (17, 20.3, -296), "TBM960_FUSELAGE_AR"), ("filet AR a-320", (15, 18.7, -320), "TBM960_FUSELAGE_AR"), ("joint a-357", (8, 13.2, -357), "TBM960_FUSELAGE_AR"), ("flanc a-170", (27.5, 3.5, -170), "TBM960_FUSELAGE_AR"), ("filet AV a-105", (24, -7, -105), "TBM960_FUSELAGE_AV"), ("porte a-215", (26, 9.5, -215), "TBM960_OUVRANTS"), ("haut a-290", (6, 30.6, -290), "TBM960_FUSELAGE_AR"), ("derive a-310", (3.5, 34, -310), "TBM960_EMPENNAGE")):
    q = jac(p, 3.5, m); print(n, "aucun" if not len(q) else "")
    for l in q: print("   aire %.0f px2 | du %.4f po/px dv %.4f po/px angle %.0f | u %s v %s" % (l[0], l[1], l[2], l[3], np.round(l[4:7], 2), np.round(l[7:10], 2)))
