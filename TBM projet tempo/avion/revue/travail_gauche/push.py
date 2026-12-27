import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
S = Scene(("CAPOT",)); C = S.V[S.F].mean(1); fn = np.cross(S.V[S.F[:, 1]] - S.V[S.F[:, 0]], S.V[S.F[:, 2]] - S.V[S.F[:, 0]]); nn = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
u = S.U[S.F].mean(1); im = S.image("TBM960_CAPOT_ALBD.PNG" if False else S.tex[S.mat[np.nonzero(np.abs(C[:, 1] + 4.39) < .3)[0][0]]][0]) if False else None
for nom, (y0, y1, a0, a1, s) in {"avant gauche (a -68.9)": (-4.80, -3.95, -68.62, -68.30, 1), "tous loquets gauche": (-14, 12, -72, -30, 1), "tous loquets droite": (-14, 12, -72, -30, -1)}.items():
    m = (C[:, 1] > y0) & (C[:, 1] < y1) & (C[:, 2] > a0) & (C[:, 2] < a1) & (C[:, 0] * s > 15); I = np.nonzero(m)[0]; al = np.zeros((len(I), 3)); mt = S.mat[I]
    for k in np.unique(mt):
        q = mt == k; t = S.tex[k]
        al[q] = lit(S.image(t[0]), u[I[q], 0], u[I[q], 1])[:, :3] if t[0] else 0
    r = (al[:, 0] > 120) & (al[:, 1] < 60) & (np.abs(nn[I, 0]) > .8); ext = np.sqrt((np.linalg.norm(fn[I], axis=1)))
    J = I[r & (ext < .5)]; deh = nn[J, 0] * s > 0
    print(nom, ": triangles rouges petits", len(J), "tournes dehors", int(deh.sum()), "tournes dedans", int((~deh).sum()))
    if len(J) and len(J) < 120:
        g = I[(al[:, 0] > 150) & (al[:, 1] > 150) & (nn[I, 0] * s > .8)]
        print("   x des lettres dehors %s   dedans %s   x de la plaque %s" % (np.round(np.unique(np.round(C[J[deh], 0], 3))[:6], 3), np.round(np.unique(np.round(C[J[~deh], 0], 3))[:6], 3), np.round(np.percentile(C[g, 0], [5, 50, 95]), 3)))
