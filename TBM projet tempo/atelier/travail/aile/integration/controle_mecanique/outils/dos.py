# dos visible : pour chaque triangle de mes modules, des rayons partent de son dos ; s'ils s'échappent, un observateur dehors voit ce dos (invisible en jeu).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; COTE = A[1]; ETATS = A[2].split("/"); MODS = A[3].split(",") if len(A) > 3 else MIENS; ND = int(A[4]) if len(A) > 4 else 40
P = lit(A[0], COTE, avion=os.path.join(chemin.DOSSIER, "references", "avion.blend"))
i = np.arange(ND * 2) + .5; ph = np.pi * (1 + 5 ** .5) * i; z = 1 - 2 * i / (ND * 2); q = np.sqrt(1 - z * z); D = np.stack([q * np.cos(ph), z, q * np.sin(ph)], 1); rng = np.random.default_rng(1)
for et in ETATS:
    e = K.lit(et); pose(P, **e); T, I, L, V, F = reunit(P); R = {}
    for k, p in enumerate(P):
        if p["mod"] not in MODS: continue
        c, t = p["c"], p["tri"]; n, ar = normales(c, t); tot = 0.0; W = []
        for j in range(len(t)):
            if ar[j] < 2e-5: continue
            m = min(12, 1 + int(ar[j] / 1.5)); u = rng.random((m, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
            if m == 1: u[:] = 1 / 3
            X = c[t[j, 0]] + u[:, :1] * (c[t[j, 1]] - c[t[j, 0]]) + u[:, 1:] * (c[t[j, 2]] - c[t[j, 0]]); dd = D[(D @ n[j]) < -.12]; g = 0
            for x in X:
                o = Vector(x - n[j] * 2e-4); f = 0
                for d in dd:
                    if T.ray_cast(o, d)[0] is None: f += 1
                if f: g += f / len(dd); W.append((ar[j] / m * f / len(dd), f / len(dd), x, dd))
            tot += ar[j] * g / m
        if tot > 0: W.sort(key=lambda w: -w[0]); R[p["nom"]] = (tot, max(w[1] for w in W), len(W), W[0][2], sorted({p["fin"][p["mat"][j]] for j in range(len(t))}) if p["fin"] else [])
    print("##### etat", et or "repos", "cote", COTE)
    for nom, (tot, fr, nb, x, fin) in sorted(R.items(), key=lambda w: -w[1][0]):
        if tot > .002: print("DOS %-30s aire vue %.4f in2, fraction max %.2f, %4d points, pire en %s" % (nom, tot, fr, nb, np.round(x, 2).tolist()))
    sys.stdout.flush()
