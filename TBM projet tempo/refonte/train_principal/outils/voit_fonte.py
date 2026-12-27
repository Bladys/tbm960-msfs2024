# voit_fonte.py <npz V,F> <sortie.png> cx,cy,cz dx,dy,dz largeur [fil=1] : maillage d'une fonderie, sans Blender ; vue orthographique depuis la direction d, haut = y ; ombrage par face (fil=0 : normales adoucies sous 35 degres)
import sys, numpy as np
from PIL import Image
z = np.load(sys.argv[1]); V, F = z["V"].astype(float), z["F"]; c, d = (np.array([float(q) for q in s.split(",")]) for s in sys.argv[3:5]); W = float(sys.argv[5]); FIL = "fil=1" in sys.argv; n = 1100
d /= np.linalg.norm(d); x = np.cross((0, 1, 0), d); x /= np.linalg.norm(x); y = np.cross(d, x); P = np.stack([(V - c) @ x, (V - c) @ y, (V - c) @ d], 1); px = np.c_[(P[:, 0] / W + .5) * n, (.5 - P[:, 1] / W) * n, P[:, 2]]
N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.linalg.norm(N, axis=1); N /= np.maximum(A, 1e-12)[:, None]; NC = np.repeat(N[:, None], 3, 1)
if not FIL:
    S = [[] for _ in V]; [S[v].append(i) for i, f in enumerate(F) for v in f]
    for i, f in enumerate(F):
        for k, v in enumerate(f): J = np.array(S[v]); J = J[N[J] @ N[i] > .82]; q = (N[J] * A[J][:, None]).sum(0); NC[i, k] = q / np.linalg.norm(q)
Z = np.full((n, n), -1e9); I = np.full((n, n, 3), 235, float); L1, L2 = (np.array(q) / np.linalg.norm(q) for q in ((-.5, .7, .6), (.8, .1, .5))); B = np.stack([x, y, d])
for i, f in enumerate(F):
    if N[i] @ d <= 0: continue
    q = px[f]; a0, a1 = np.floor(q[:, :2].min(0)).astype(int), np.ceil(q[:, :2].max(0)).astype(int); a0, a1 = np.maximum(a0, 0), np.minimum(a1, n - 1)
    if (a1 < a0).any(): continue
    X, Y = np.meshgrid(np.arange(a0[0], a1[0] + 1), np.arange(a0[1], a1[1] + 1)); e = lambda a, b: (b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0]); s = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])
    if abs(s) < 1e-9: continue
    w = np.stack([e(q[1], q[2]), e(q[2], q[0]), e(q[0], q[1])], -1) / s; m = (w > -1e-6).all(-1); h = w @ q[:, 2]; S_ = Z[a0[1]:a1[1] + 1, a0[0]:a1[0] + 1]; m &= h > S_; S_[m] = h[m]; nn = w[m] @ (NC[i] @ B.T); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]
    l = 60 + 120 * np.clip(nn @ L1, 0, 1) + 50 * np.clip(nn @ L2, 0, 1); hh = np.clip((nn @ ((L1 + (0, 0, 1)) / np.linalg.norm(L1 + (0, 0, 1)))), 0, 1) ** 60 * 60; col = np.clip(l + hh, 0, 255)
    if FIL: col = np.where(w[m].min(1) * abs(s) / max(1, np.abs(q[:, :2] - np.roll(q[:, :2], 1, 0)).max()) < .8, 40, col)
    I[a0[1]:a1[1] + 1, a0[0]:a1[0] + 1][m] = col[:, None]
Image.fromarray(I.astype(np.uint8)).save(sys.argv[2])
