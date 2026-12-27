# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from apercu import *
def nor(P, boucle):
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1) if boucle else np.gradient(P, axis=1); dv = np.gradient(P, axis=0); n = np.cross(du, dv); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
def dens(P, N, k, boucle):
    f = lambda A: np.concatenate([A[:-1] * (1 - i / k) + A[1:] * i / k for i in range(k)]); g = (lambda A: np.concatenate([A * (1 - i / k) + np.roll(A, -1, 1) * i / k for i in range(k)], 1)) if boucle else (lambda A: np.concatenate([A[:, :-1] * (1 - i / k) + A[:, 1:] * i / k for i in range(k)], 1)); return g(f(P)), g(f(N))
if __name__ == "__main__":
    z = np.load(FV.V + "travail/haute.npz"); S = []; col = dict(cuir=(.50, .52, .56), bague=(.62, .64, .68), corps=(.62, .64, .68), pil=(.62, .64, .68), nez=(.62, .64, .68))
    for sx, c in ((1, 0), (-1, 1)):
        for nom in ("corps", "cuir%d" % c, "bague", "pil", "nez"):
            P = z[nom].astype(float); b = nom not in ("pil", "nez"); N = nor(P, b) * (-1 if nom == "nez" else 1)
            if nom[:4] in ("cuir", "bagu", "corp"): N *= np.sign((N * (P - P.mean(1, keepdims=True))).sum(-1).mean())
            k = {"corps": 6, "bague": 5}.get(nom, 3); P2, N2 = dens(P, N, k, b); S.append(((P2 * [sx, 1, 1]).reshape(-1, 3), (N2 * [sx, 1, 1]).reshape(-1, 3), col[nom.rstrip("01")]))
        F = z["fils%d" % c].astype(float); X, n = F[..., :3], F[..., 3:]; X = np.concatenate([X + d * .2 * np.cross(n, np.gradient(X, axis=1) / np.linalg.norm(np.gradient(X, axis=1), axis=-1, keepdims=True)) for d in (-1, 0, 1)]); n = np.concatenate([n] * 3); X = np.concatenate([X[:, :-1] * (1 - i / 6) + X[:, 1:] * i / 6 for i in range(6)], 1); n = np.concatenate([n[:, :-1]] * 6, 1); S.append(((X * [sx, 1, 1]).reshape(-1, 3), (n * [sx, 1, 1]).reshape(-1, 3), (.35, .36, .38)))
    L = []; V_ = (("E", 1, (3140, 1880, 3560, 2400)), ("E", 1, (1840, 1270, 2420, 1980)), ("D", 1, (1200, 1980, 1500, 2360)), ("E", 1, (2850, 1400, 3350, 1840)))
    for im, k, b in V_: a, c = photo(im, b, 620, .5), dessine(S, im, k, b, 620, g=.55); w = Image.new("RGB", (1240, a.size[1])); w.paste(a, (0, 0)); w.paste(c, (620, 0)); L.append(w)
    for i, w in enumerate(L): w.save(Z + "ha%d.png" % i); print(w.size)
