# -*- coding: utf-8 -*-
"""surf2.py <npz> <sortie.png> [a0 a1] : zebre analytique du flanc gauche vu de cote (rayures de l'examen) et norme de la derivee seconde des normales (cassures)."""
import sys, numpy as np
from PIL import Image, ImageDraw
f, out = sys.argv[1:3]; z = np.load(f); th, a, P, N = z["th"], z["a"], z["P"].astype(float), z["N"].astype(float)
a0, a1 = (float(x) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (-73.4, -200.); K = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
j = np.flatnonzero((a <= a0) & (a >= a1)); ys = np.arange(40, -30, -.1); xs = np.arange(a0, a1, -.1); aa = a[j]
def zebre(N, V):
    V = np.array(V, float); V /= np.linalg.norm(V); R = V - 2 * (N @ V)[..., None] * N; x = np.arctan2(R[..., 1], np.hypot(R[..., 0], R[..., 2])) * 14 * K; return np.sin(x * 2 * np.pi / 1.6)
def plaque(F):      # F(th, a) -> image (y, a)
    I = np.zeros((len(ys), len(xs))); ia = np.interp(-xs, -aa, np.arange(len(aa))); g = np.zeros((len(ys), len(aa)))
    for k, jj in enumerate(j): y = P[:, jj, 1]; g[:, k] = np.interp(ys, y[::-1], F[:, jj][::-1], left=np.nan, right=np.nan)
    i0 = np.clip(ia.astype(int), 0, len(aa) - 2); t = ia - i0; return g[:, i0] * (1 - t) + g[:, i0 + 1] * t
def champ(V):
    G = np.stack([plaque(N[..., k]) for k in range(3)], -1); G /= np.linalg.norm(G, axis=-1, keepdims=True); im = zebre(np.nan_to_num(G), V); r = np.where(im > 0, 225, 25).astype(np.uint8); r[np.isnan(G[..., 0])] = 120; return r
L = [champ((-1, -.05, .0)), champ((-1, -.35, -.5))]
# cassures : derivee seconde de N le long de l'arc (theta) et le long de a, en degres par pouce^2
ds = np.linalg.norm(np.diff(P, axis=0), axis=2); d1 = np.degrees(np.linalg.norm(np.diff(N, axis=0), axis=2)) / ds; c_t = np.zeros(N.shape[:2]); c_t[1:-1] = np.abs(np.diff(d1, axis=0)) / ((ds[1:] + ds[:-1]) / 2)
da = np.linalg.norm(np.diff(P, axis=1), axis=2); d2 = np.degrees(np.linalg.norm(np.diff(N, axis=1), axis=2)) / da; c_a = np.zeros(N.shape[:2]); c_a[:, 1:-1] = np.abs(np.diff(d2, axis=1)) / ((da[:, 1:] + da[:, :-1]) / 2)
for c, s in ((c_t, 2.0), (c_a, 1.0)): I = plaque(c); L.append(np.nan_to_num(np.clip(I / s, 0, 1) * 255, nan=120).astype(np.uint8))
H = np.concatenate([np.concatenate(L[:2], 0), np.concatenate(L[2:], 0)], 1); im = Image.fromarray(H); im.save(out); print(im.size)
