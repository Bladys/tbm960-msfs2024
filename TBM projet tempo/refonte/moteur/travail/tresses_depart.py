import pickle, numpy as np
TR = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
G = pickle.load(open(TR + "sources.pkl", "rb")); N = {t["no"]: (n, t) for n in G for t in G[n]["tubes"]}
def pts(tri, pas=.12):
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]; l = np.sqrt(np.maximum.reduce([((a - b) ** 2).sum(1), ((b - c) ** 2).sum(1), ((c - a) ** 2).sum(1)])); k = np.clip(np.ceil(l / pas).astype(int), 1, 30); X, W = [], []
    for m in np.unique(k):
        u, v = np.meshgrid(np.arange(m + 1), np.arange(m + 1)); q = u + v <= m; u, v = u[q] / m, v[q] / m; s = k == m; X.append((a[s][:, None] * (1 - u - v)[None, :, None] + b[s][:, None] * u[None, :, None] + c[s][:, None] * v[None, :, None]).reshape(-1, 3)); W.append(np.repeat(np.flatnonzero(s), len(u)))
    return np.concatenate(X), np.concatenate(W)
for no in (170, 173, 176, 179, 168, 166, 167, 163, 169, 180, 181, 182, 199, 200, 96, 164, 165, 153, 141):
    n, t = N[no]
    for i, q in ((0, t["P"][0]), (1, t["P"][-1])):
        R = []
        for m, g in G.items():
            tri = g["tri"]; s = (np.abs(tri.mean(1) - q).max(1) < 9)
            if not s.any(): continue
            X, w = pts(tri[s]); tid = np.asarray(g["tid"])[s][w]; d = np.linalg.norm(X - q, axis=1); d[tid == no] = 99
            for u in np.unique(tid):
                e = d[tid == u].min()
                if e < 3: R.append((e, m + (" n%d" % u if u >= 0 else "")))
        R.sort(); print("n%d %s (%.1f %.1f s%.1f) r%.2f :" % (no, "debut" if i == 0 else "fin", q[0], q[1], -3.85 - q[2], t["r"].max()), " ; ".join("%s %.2f" % (b, a - t["r"].max()) for a, b in R[:7]))
