# -*- coding: utf-8 -*-
"""vite.py <sortie.jpg> <niveau> x y a  x y a  champ [largeur] : vue rapide sans Blender (oeil, cible en pouces H), facettes et aretes visibles. Sert a verifier la forme basse avant de lancer un calcul."""
import sys, math, numpy as np
from PIL import Image
from heurts import lit
MM = 25.4; DOS = {}; FIN = {}
def vue(P, oeil, cible, champ, W=1500, H=1000, aretes=True, sauf=(), bavard=True):
    e, c = np.array(oeil, float) * MM, np.array(cible, float) * MM; f = c - e; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); u = u if u[1] > 0 else -u; F = W / 2 / math.tan(math.radians(champ) / 2); Z = np.full((H, W), 1e9); I = np.full((H, W, 3), 205, np.uint8); rng = np.random.default_rng(2); L = np.array([.35, .85, -.4]); L /= np.linalg.norm(L)
    N_ = np.full((H, W), -1); noms = list(P)
    for num, (k, (V, T, _)) in enumerate(P.items()):
        if k in sauf: continue
        col = 90 + rng.random(3) * 120; q = V - e; z = q @ f; ok = z[T].min(1) > 5; T = T[ok]; x = W / 2 + F * (q @ r) / z; y = H / 2 - F * (q @ u) / z; X = np.stack([x[T], y[T]], -1); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); nn = np.linalg.norm(n, axis=1); n = n / np.maximum(nn, 1e-12)[:, None]; dos = (n * (V[T[:, 0]] - e)).sum(1) > 0
        s = (X[:, 1, 0] - X[:, 0, 0]) * (X[:, 2, 1] - X[:, 0, 1]) - (X[:, 2, 0] - X[:, 0, 0]) * (X[:, 1, 1] - X[:, 0, 1])
        for t in np.nonzero(np.abs(s) > 1e-9)[0]:
            a, b, g = X[t]; u0, u1, v0, v1 = max(0, int(min(a[0], b[0], g[0]))), min(W - 1, int(max(a[0], b[0], g[0])) + 1), max(0, int(min(a[1], b[1], g[1]))), min(H - 1, int(max(a[1], b[1], g[1])) + 1)
            if u1 < u0 or v1 < v0: continue
            xx, yy = np.meshgrid(np.arange(u0, u1 + 1) + .5, np.arange(v0, v1 + 1) + .5); w1 = ((xx - a[0]) * (g[1] - a[1]) - (g[0] - a[0]) * (yy - a[1])) / s[t]; w2 = ((b[0] - a[0]) * (yy - a[1]) - (xx - a[0]) * (b[1] - a[1])) / s[t]; w0 = 1 - w1 - w2; m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not m.any(): continue
            zz = 1 / (w0 / z[T[t, 0]] + w1 / z[T[t, 1]] + w2 / z[T[t, 2]]); S = Z[v0:v1 + 1, u0:u1 + 1]; m &= zz < S
            if not m.any(): continue
            S[m] = zz[m]; N_[v0:v1 + 1, u0:u1 + 1][m] = num if dos[t] else -1; lum = .35 + .65 * max(0., float(n[t] @ L)) if not dos[t] else None; C = np.clip(col * lum, 0, 255) if lum is not None else np.array([255, 0, 0]); K = I[v0:v1 + 1, u0:u1 + 1]; K[m] = C
            if aretes:
                h = [abs(s[t]) / max(1e-9, np.hypot(*(p - q_))) for p, q_ in ((b, g), (g, a), (a, b))]; bo = m & ((w0 * h[0] < .7) | (w1 * h[1] < .7) | (w2 * h[2] < .7)); K[bo] = C * .55
    FIN.clear(); FIN.update({noms[q]: int((N_ == q).sum()) for q in np.unique(N_) if q >= 0})
    if bavard: print('dos visibles', FIN)
    return Image.fromarray(I)
if __name__ == "__main__":
    a = sys.argv; v = [float(x) for x in a[3:10]]; W = int(a[10]) if len(a) > 10 else 1500; vue(lit(int(a[2])), v[:3], v[3:6], v[6], W, W * 2 // 3, aretes=a[2] == "0", sauf=("SOL_001",) if "ouvre" in a else ()).save(a[1], quality=92)
