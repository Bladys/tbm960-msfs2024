# faces confondues : deux nappes de même sens à moins de 0,2 mm (0,0079 in) l'une de l'autre et vues du dehors
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; COTE = A[1]; ETATS = A[2].split("/"); E0 = float(A[3]) if len(A) > 3 else .0079
P = lit(A[0], COTE, etiquettes=True); i = np.arange(60) + .5; ph = np.pi * (1 + 5 ** .5) * i; z = 1 - 2 * i / 60; q = np.sqrt(1 - z * z); D = np.stack([q * np.cos(ph), z, q * np.sin(ph)], 1); rng = np.random.default_rng(2)
for et in ETATS:
    pose(P, **K.lit(et)); T, I, L, V, F = reunit(P); N, AR = normales(V, F); mien = np.array([p["mod"] in MIENS for p in P]); lo = np.array([p["c"].min(0) for p in P]); hi = np.array([p["c"].max(0) for p in P]); R = {}
    Lo, Hi = lo[mien], hi[mien]; C = V[F].mean(1); FIN = [P[I[j]]["fin"][P[I[j]]["mat"][L[j]]] if P[I[j]]["fin"] else "" for j in range(len(F))]
    for j in range(len(F)):
        if AR[j] < 1e-6: continue
        if not mien[I[j]]:
            a, b = V[F[j]].min(0) - .02, V[F[j]].max(0) + .02
            if not ((Lo <= b) & (Hi >= a)).all(1).any(): continue
        m = min(60, max(1, int(np.ceil(AR[j] / .03)))); u = rng.random((m, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
        if m == 1: u[:] = 1 / 3
        A0, B0, C0 = V[F[j]]; X = A0 + u[:, :1] * (B0 - A0) + u[:, 1:] * (C0 - A0); n = N[j]
        for x in X:
            o = x + n * E0; reste = 2 * E0; d = Vector(-n); base = 0.0
            for _ in range(6):
                h, nn, k, s = T.ray_cast(Vector(o), d, reste)
                if h is None: break
                base += s; reste -= s + 1e-6; o = np.array(h) - n * 1e-6
                if k == j: continue
                if not (mien[I[j]] or mien[I[k]]): continue
                if N[k] @ n < .94: continue
                if set(F[k]) & set(F[j]): continue                      # voisins d'une même nappe
                if I[k] == I[j] and FIN[k] == FIN[j]: continue
                ecart = E0 - base; dehors = 0
                y = x + n * .012
                for w in D[(D @ n) > .1]:
                    if T.ray_cast(Vector(y), w)[0] is None: dehors += 1
                if dehors:
                    key = tuple(sorted((P[I[j]]["nom"], P[I[k]]["nom"]))); r = R.setdefault(key, dict(a=0.0, e=[], x=[], f=set(), v=0)); r["a"] += AR[j] / m / 2; r["e"].append(abs(ecart)); r["x"].append(x); r["f"].add((FIN[j], FIN[k])); r["v"] = max(r["v"], dehors)
                break
    print("##### etat", et or "repos", "cote", COTE)
    for (a, b), r in sorted(R.items(), key=lambda w: -w[1]["a"]):
        X = np.array(r["x"]); print("CONFOND %-28s %-28s aire %.3f in2, ecart %.4f a %.4f in (mediane %.4f), visible %d/27, boite %s .. %s, %s" % (a, b, r["a"], min(r["e"]), max(r["e"]), np.median(r["e"]), r["v"], X.min(0).round(2).tolist(), X.max(0).round(2).tolist(), sorted(r["f"])[:2]))
    sys.stdout.flush()
