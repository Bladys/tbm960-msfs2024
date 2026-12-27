# nez#3 a droite : l'arrondi avant du capot, couleur a droite contre couleur en miroir a gauche, et rang des couleurs le long de l'arrondi
import sys; sys.argv = ["lod"]; exec(open(r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors/lod.py", encoding="utf-8").read())
X, N, C, no = pts("TBM960_CAPOT_LOD0", 1500000)["TBM960_CAPOT"]; z = (no == "CAPOT_FIXE") & (X[:, 2] > -9) & (X[:, 1] > -9) & (X[:, 1] < 6) & (np.abs(X[:, 0]) > 8.5) & (N[:, 2] > -.2); G, D_ = z & (X[:, 0] > 0), z & (X[:, 0] < 0)
print("points gauche, droite :", G.sum(), D_.sum()); d, i = cKDTree(X[G]).query(X[D_] * [-1, 1, 1], k=4); e = np.abs(C[D_][:, None] - C[G][i]).max(2).min(1); ok = d[:, 0] < .15; bad = ok & (e > 60); print("ecart droite / gauche > 60 : %.2f %% des points" % (100 * bad.sum() / ok.sum())); Q = X[D_][bad]; print("ou :", Q.min(0).round(2) if len(Q) else "", Q.max(0).round(2) if len(Q) else "")
nom = lambda c: "rouge" if c[0] - c[1] > 60 else "blanc" if c.min() > 215 else "argent" if c.min() > 150 else "gris" if c.min() > 90 else "sombre"
for s in (1, -1):
    for a0 in (-.8, -1.2, -1.8, -2.6, -3.6, -5):
        m = z & (X[:, 0] * s > 0) & (np.abs(X[:, 2] - a0) < .12) & (N[:, 0] * s > .15); o = np.argsort(-X[m][:, 1]); y = X[m][o][:, 1]; c = [nom(k) for k in C[m][o]]; r = []
        for yy, cc in zip(y, c):
            if not r or r[-1][0] != cc: r.append([cc, yy, 1])
            else: r[-1][2] += 1
        print("cote", s, "a", a0, [(q[0], round(float(q[1]), 2)) for q in r if q[2] > 6][:12])
