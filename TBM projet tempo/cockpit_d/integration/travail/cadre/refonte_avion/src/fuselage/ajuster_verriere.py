"""Verriere : surface R(theta, a) la plus lisse passant par le profil central, la couture du cadre, les coins de vitres releves et la cabine."""
import os, sys, numpy as np
from scipy.sparse import coo_matrix, vstack
from scipy.sparse.linalg import spsolve
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage"]
import surface_fuselage as S
from calque import sur_surface
from couture_pb import L as COUTURE
Y0 = S.Y0
CENTRE = S.pchip(*S._t("-93.75/18.395 -97.1/19.95 -99.8/21.5 -104.4/24.05 -109/26.35 -113.5/28.5 -118.1/30.45 -122.7/32.25 -125.7/33.3 -129.6/34.5 -134.3/35.72 -138.9/36.4 -143.1/36.7 -150/36.7"))
COINS = [(2.6, 19.63, -96.65), (2.7, 32.2, -122.0), (19.2, 28.1, -128.2), (24.9, 15.1, -107.05)]                                                                                 # coins de la glace (faisceau)
def couture():
    """couture moyenne des trois photos : theta -> a, sur la surface du nez."""
    T, A = [], []
    for k, P in COUTURE.items():
        X = sur_surface(k, P, S.pont); X = X[np.isfinite(X[:, 0])]; X = X[X[:, 0] > (15 if k == "n330kt" else 13)]; T += list(np.arctan2(X[:, 0], X[:, 1] - Y0)); A += list(X[:, 2])
    T, A = np.array(T), np.array(A); q = np.radians(np.arange(38, 77, 2.0)); w = np.exp(-.5 * ((q[:, None] - T) / np.radians(2.5)) ** 2); m = []
    for i in range(len(q)):                                                     # regression lineaire locale
        W = w[i]; X = np.c_[np.ones(len(T)), T - q[i]]; m.append(np.linalg.lstsq(X * W[:, None], A * W, rcond=None)[0][0])
    x = np.r_[np.linspace(0, 22, 23), 23.0]; q0 = np.arctan2(x, S.PIED_Y(x) - Y0); a0 = S.PIED_A(x); m = np.array(m); g = (q <= np.radians(75.5)) & (q > q0[-1] + np.radians(3.0)); print("couture : pied |x| 23 a", a0[-1], "; flanc :", "  ".join("%.0f/%.2f" % (np.degrees(u), v) for u, v in zip(q, m) if u > np.radians(56))); q, m = np.r_[q0, q[g]], np.r_[a0, m[g]]; f = S.pchip(q, m); t = np.linspace(0, q[-1], 160); return t, np.minimum.accumulate(f(t))
def ajuste(dt=1.0, da=.5, a0=-156.0, a1=-88.0, tmax=125, lisse=.35):
    T = np.radians(np.arange(0, tmax + dt / 2, dt)); A = np.arange(a0, a1 + da / 2, da); nt, na = len(T), len(A); ix = lambda i, j: i * na + j; L = []; B = []; Q, G = np.meshgrid(T, A, indexing="ij"); tub = S.tube(Q, G)
    def eq(I, J, V, b, n): L.append(coo_matrix((V, (I, J)), shape=(n, nt * na))); B.append(np.broadcast_to(b, (n,)).astype(float))
    ds = np.radians(dt) * 25; aire = np.sqrt(ds * da)
    i, j = np.meshgrid(np.arange(nt), np.arange(1, na - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); n = len(i); k = np.arange(n); w = lisse * aire / da ** 2; eq(np.r_[k, k, k], np.r_[ix(i, j - 1), ix(i, j), ix(i, j + 1)], np.r_[np.full(n, w), np.full(n, -2 * w), np.full(n, w)], 0, n)
    i, j = np.meshgrid(np.arange(0, nt - 1), np.arange(na), indexing="ij"); i, j = i.ravel(), j.ravel(); n = len(i); k = np.arange(n); w = lisse * aire / ds ** 2; eq(np.r_[k, k, k], np.r_[ix(np.abs(i - 1), j), ix(i, j), ix(i + 1, j)], np.r_[np.full(n, w), np.full(n, -2 * w), np.full(n, w)], 0, n)
    i, j = np.meshgrid(np.arange(0, nt - 1), np.arange(0, na - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); n = len(i); k = np.arange(n); w = 1.41 * lisse * aire / (ds * da); eq(np.r_[k, k, k, k], np.r_[ix(i, j), ix(i + 1, j), ix(i, j + 1), ix(i + 1, j + 1)], np.r_[np.full(n, w), np.full(n, -w), np.full(n, -w), np.full(n, w)], 0, n)
    # cabine et flancs : poids progressif
    flanc = np.clip((np.degrees(Q) - 74) / 8, 0, 1); arr = np.clip((-139 - G) / 12, 0, 1); p = np.maximum(flanc, arr) ** 2; m = p > 0; i, j = np.nonzero(m); n = len(i); w = p[m] / .04 * aire; eq(np.arange(n), ix(i, j), w, w * tub[m], n)
    def points(X, sig):                                                         # points de la surface, interpolation bilineaire
        X = np.asarray(X, float); th = np.arctan2(X[:, 0], X[:, 1] - Y0); r = np.hypot(X[:, 0], X[:, 1] - Y0); u = th / np.radians(dt); v = (X[:, 2] - a0) / da; i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; n = len(X); k = np.arange(n); s = 1 / sig
        eq(np.r_[k, k, k, k], np.r_[ix(i, j), ix(i + 1, j), ix(i, j + 1), ix(i + 1, j + 1)], np.r_[(1 - u) * (1 - v) * s, u * (1 - v) * s, (1 - u) * v * s, u * v * s], r * s, n)
    g = np.arange(-149.75, -93.8, .5); q = np.clip((-g - 132) / 14, 0, 1); q = q ** 3 * (10 - 15 * q + 6 * q * q); points(np.c_[np.zeros(len(g)), CENTRE(g) * (1 - q) + S.TOIT(g) * q, g], .08)
    st, sa = couture(); r = S.pont(st, sa); points(np.c_[r * np.sin(st), Y0 + r * np.cos(st), sa], .10); points(COINS, .12)
    M = vstack(L).tocsr(); b = np.concatenate(B); R = spsolve((M.T @ M).tocsc(), M.T @ b).reshape(nt, na)
    # raccord exact sur la couture : l'ecart residuel est resorbe en 3 po derriere elle
    np.savez(os.path.join(ICI, "verriere.npz"), th=T, a=A, R=R, sth=st, sa=sa); S._V = None; e = r - S.verriere(st, sa); print("ecart a la couture avant correction : max %.3f po" % np.abs(e).max()); E = np.interp(T, st, e, right=0)
    d = np.interp(T, st, sa)[:, None] - A[None]; R = R + E[:, None] * np.exp(-np.clip(d, 0, None) / 3.0) * (T[:, None] <= st[-1]); np.savez(os.path.join(ICI, "verriere.npz"), th=T, a=A, R=R, sth=st, sa=sa); S._V = None
    for c in COINS: t = np.arctan2(c[0], c[1] - Y0); print("coin", c, "ecart radial %.2f po" % (np.hypot(c[0], c[1] - Y0) - S.verriere(t, c[2])))
    return T, A, R
if __name__ == "__main__":
    T, A, R = ajuste(); st, sa = S._verriere()[3:]; print("couture :", "  ".join("%.0f/%.1f" % (np.degrees(st[i]), sa[i]) for i in range(0, 160, 12)))
    for a in (-98, -104, -110, -116, -122, -128, -134, -140, -146): t = np.radians([0, 15, 30, 45, 60, 75, 90]); r = S.rayon(t, a); x, y = S.xy(t, r); print(a, " ".join("%.1f/%.1f" % q for q in zip(x, y)), "  tube %s" % np.round(S.tube(t, a) - r, 1))
