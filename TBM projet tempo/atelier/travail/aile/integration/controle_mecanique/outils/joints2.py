import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]
for cote in ("g", "d"):
    P = lit(A[0], cote); N_ = {p["nom"]: p for p in P}
    for nom in ("AILERON_JOINT_NOIR", "SPOILER_JOINT_NOIR"):
        R = []
        for k in range(71):
            al = -20 + k * .5; pose(P, aileron=al); c = N_[nom]["c"]; h = np.array([float(np.ravel(G.y_haut(v[0], np.array([v[2]])))[0]) for v in c]); b = np.array([float(np.ravel(G.y_bas(v[0], np.array([v[2]])))[0]) for v in c]); e = c[:, 1] - h; f = b - c[:, 1]; R.append((al, e.max(), f.max(), c[int(np.argmax(e))].round(2).tolist()))
        w = max(R, key=lambda r: r[1]); z = max(R, key=lambda r: r[2]); print(cote, nom, "plus haut point par rapport a la peau d'extrados (negatif = dessous) : %.4f in a %.1f deg en %s ; au repos %.4f ; par rapport a l'intrados : %.4f a %.1f deg" % (w[1], w[0], w[3], [r for r in R if r[0] == 0][0][1], z[2], z[0]))
        if nom.startswith("SPOILER"): print("     par angle :", [(r[0], round(r[1], 3)) for r in R[::7]])
