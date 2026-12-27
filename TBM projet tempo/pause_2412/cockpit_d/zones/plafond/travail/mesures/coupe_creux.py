"""Coupe d'un creux du plafond et de la garniture de `coque` : dans le repere de la piece (mm), ou passe chaque peau le long d'une ligne."""
import runpy, io, contextlib, numpy as np, sys
ARGS = sys.argv[1:]; sys.argv = ["verif.py"]; b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__")
S = Q["S"]; z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz", allow_pickle=True); CT = {}
for f in z.files:
    if f.endswith("_b_v"):
        i = f[:-4]; v = np.asarray(z[i + "_b_v"], float); q = np.asarray(z[i + "_b_q"], int)
        if len(q): CT[i] = v[np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])]
def coupe(T, o, n, u, w):
    """Segments (u, w) en mm de la coupe des triangles T (pouces) par le plan (o, n)."""
    d = (T - o) @ n * 25.4; r = []
    for t, e in zip(T, d):
        if (e > 0).all() or (e < 0).all(): continue
        p = []
        for i in range(3):
            j = (i + 1) % 3
            if (e[i] > 0) != (e[j] > 0): k = e[i] / (e[i] - e[j]); p.append(t[i] + k * (t[j] - t[i]))
        if len(p) == 2: p = [((q - o) @ u * 25.4, (q - o) @ w * 25.4) for q in p]; r.append(p)
    return r
import json
O = json.load(open("../sortie/ouvertures.json", encoding="utf-8"))["trous"]
for cle in ARGS:
    V, K = S[cle + "_FIXE"] if cle + "_FIXE" in S else S[cle]; c = np.array(O[cle]["contour"], float); o = c.mean(0); u, s, vt = np.linalg.svd(c - o); n = vt[2] * (-1 if vt[2][1] > 0 else 1)      # n : vers la cabine (bas)
    for nom, ax in (("suivant a", np.array([0, 0, 1.0])), ("suivant x", np.array([1.0, 0, 0]))):
        e = ax - (ax @ n) * n; e /= np.linalg.norm(e); m = np.cross(n, e); print("==", cle, nom, "(position le long, hauteur vers la cabine), mm")
        A = coupe(V[K] / 25.4, o, m, e, n); print("  piece :", sorted({tuple(np.round(p, 1)) for s_ in A for p in s_}))
        for i, T in CT.items():
            if np.abs(T.reshape(-1, 3) - o).max(1).min() > 6: continue
            G = [s_ for s_ in coupe(T, o, m, e, n) if min(abs(p[0]) for p in s_) < 70 and min(abs(p[1]) for p in s_) < 60]
            if G: print("  garniture", i, ":", [tuple(tuple(np.round(p, 1)) for p in s_) for s_ in G][:14])
