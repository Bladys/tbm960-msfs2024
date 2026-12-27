import sys; sys.argv = ["lod"]; exec(open(r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors/lod.py", encoding="utf-8").read().replace("ar.sum() / 2 * 3)", "ar.sum() / 2 * 160)"))
X, N, C, no = pts("TBM960_CAPOT_LOD0", 6000000)["TBM960_CAPOT"]; z = (no == "CAPOT_FIXE") & (X[:, 2] > -9) & (X[:, 1] > -9) & (X[:, 1] < 6) & (np.abs(X[:, 0]) > 8) ; X, N, C = X[z], N[z], C[z]; G, D_ = X[:, 0] > 0, X[:, 0] < 0
print("points gauche, droite :", G.sum(), D_.sum(), "a de %.2f a %.2f" % (X[:, 2].min(), X[:, 2].max())); T3 = cKDTree(np.c_[X[G], N[G] * .3]); d, i = T3.query(np.c_[X[D_] * [-1, 1, 1], N[D_] * [-.3, .3, .3]], k=6); e = np.abs(C[D_][:, None] - C[G][i]).max(2).min(1); ok = d[:, 0] < .15; bad = ok & (e > 60); print("ecart droite / gauche > 60 : %.2f %% de %d points" % (100 * bad.sum() / max(ok.sum(), 1), ok.sum())); Q = X[D_][bad]
if len(Q): print("ou :", Q.min(0).round(2), Q.max(0).round(2), "exemples", [(Q[k].round(2).tolist(), C[D_][bad][k].tolist()) for k in range(0, len(Q), max(1, len(Q) // 6))])
nom = lambda c: "rouge" if c[0] - c[1] > 60 else "blanc" if c.min() > 215 else "argent" if c.min() > 150 else "gris" if c.min() > 90 else "sombre"
AS = {1: X[G][:, 2].max(), -1: X[D_][:, 2].max()}; print("bord avant : gauche %.2f, droite %.2f" % (AS[1], AS[-1]))
for s in (1, -1):
    for a0 in AS[s] - np.array([.08, .2, .4, .7, 1.1, 1.8, 3]):
        m = (X[:, 0] * s > 0) & (np.abs(X[:, 2] - a0) < .06) ; o = np.argsort(-X[m][:, 1]); y = X[m][o][:, 1]; c = [nom(k) for k in C[m][o]]; r = []
        for yy, cc in zip(y, c):
            if not r or r[-1][0] != cc: r.append([cc, yy, 1])
            else: r[-1][2] += 1
        print("cote", s, "a %.2f" % a0, len(y), [(q[0], round(float(q[1]), 2)) for q in r if q[2] > 2][:10])
