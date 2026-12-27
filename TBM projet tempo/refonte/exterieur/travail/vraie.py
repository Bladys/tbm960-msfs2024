"""vraie.py : rend notre avion exactement comme une vraie photo calee (oeil, angles, focale, deformation de l'objectif), sur un cadre de cette photo"""
import numpy as np
from cam import base
from rendu import *
def defait(x, y, k1, k2):
    u, v = x.copy(), y.copy()
    for _ in range(25): r2 = u * u + v * v; k = 1 + k1 * r2 + k2 * r2 * r2; u, v = x / k, y / k
    return u, v
def vue_d(S, q, C, L, W0, H0, ss=2, **kw):
    x0, y0, x1, y1 = C; H = int(round(L * (y1 - y0) / (x1 - x0))); yy, xx = np.mgrid[0:H, 0:L]; X = x0 + (xx + .5) / L * (x1 - x0); Y = y0 + (yy + .5) / H * (y1 - y0); u, v = defait((X - W0 / 2) / q[6], -(Y - H0 / 2) / q[6], q[7], q[8]); a, r, h = base(q); D_ = a + r * u[..., None] + h * v[..., None]; D_ /= np.linalg.norm(D_, axis=2, keepdims=True); dn = D_[H // 2, L // 2]; r2 = r - dn * (r @ dn); r2 /= np.linalg.norm(r2); h2 = np.cross(r2, dn); z = D_ @ dn; U, V = (D_ @ r2) / z, (D_ @ h2) / z; tx, ty = np.abs(U).max() * 1.005, np.abs(V).max() * 1.005; M = int(L * ss * 1.1); N = int(M * ty / tx); im, Q, Z = rend(S, camera(q[:3], dn, r2, ty), M, N, None, **kw); a_ = np.asarray(im, float); fx, fy = (U + tx) / (2 * tx) * M - .5, (ty - V) / (2 * ty) * N - .5
    o = 0
    for dx in (-.5, .5) if ss > 1 else (0,):
        for dy in (-.5, .5) if ss > 1 else (0,):
            xf, yf = np.clip(fx + dx, 0, M - 2), np.clip(fy + dy, 0, N - 2); xi, yi = xf.astype(int), yf.astype(int); s, t = (xf - xi)[..., None], (yf - yi)[..., None]; o = o + (a_[yi, xi] * (1 - s) + a_[yi, xi + 1] * s) * (1 - t) + (a_[yi + 1, xi] * (1 - s) + a_[yi + 1, xi + 1] * s) * t
    o = Image.fromarray(np.clip(o / (4 if ss > 1 else 1), 0, 255).astype(np.uint8)); S.vq = Q[np.clip(np.round(fy).astype(int), 0, N - 1), np.clip(np.round(fx).astype(int), 0, M - 1)]; S.vz = Z[np.clip(np.round(fy).astype(int), 0, N - 1), np.clip(np.round(fx).astype(int), 0, M - 1)]; S.vI = S.der_I[np.clip(np.round(fy).astype(int), 0, N - 1), np.clip(np.round(fx).astype(int), 0, M - 1)]; return o
