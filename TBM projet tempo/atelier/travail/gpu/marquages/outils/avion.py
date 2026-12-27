# -*- coding: utf-8 -*-
"""Silhouette de l'avion : sommets poses a la main, ajustes sur le contour (x > 2490)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ajuste import *
V = encre(Image.open(SRC)); K = .5
S = [(2480,914.5,0,0,K),(2546,922.5,20,35,K),(2702,851,0,0,K),(2588,815.5,4,4,K),(2551,823.5,8,8,K),(2530,816,6,6,K),(2542,807,4,6,K),(2561,801,4,4,K),(2545,794,0,0,K),(2300,690,4,4,K),(2302,679.5,4,4,K),(2663,759,0,0,K),(2695,748,14,12,K),(2788,776,0,0,K),(2999,616.5,14,10,K),(3097,622,24,14,K),(2927,817,4,4,K),(3055,861,5,5,K),(3040,880,3,3,K),(3247,988,3,4,K),(3238,995,3,3,K),(2829,891,8,8,K),(2634,982.7,115,110,K),(2480,962.5,0,0,K)]
if __name__ == "__main__":
    r = max(contours(V, 128.0), key=lambda c: np.ptp(c[:, 0]) if 600 < c[:, 1].min() < 700 else 0); Q = espace(r, 4.0); Q = Q[Q[:, 0] > 2492]; S0 = np.array(S, float); m = len(S0); L = np.ones((m, 5), bool); L[0] = L[-1] = False
    for i in range(m):
        if S0[i, 2] + S0[i, 3] == 0: L[i, 2:] = False
    ech = np.tile([1, 1, 1, 1, .02], (m, 1))[L]; x0 = S0[L] / ech; vifs = np.array([s[:2] for s in S0[1:-1] if s[2] + s[3] < 9])
    d = np.hypot(*(Q[:, None] - vifs[None]).transpose(2, 0, 1)).min(1); w = np.where(d < 7, .45, 1.0)

    def f(x):
        T = S0.copy(); T[L] = x * ech; P = coins(T); return np.r_[ecarts(P, Q, True) * w, .03 * (x - x0)]
    lo = np.tile([-np.inf, -np.inf, 0, 0, .30], (m, 1))[L] / ech; hi = np.tile([np.inf, np.inf, np.inf, np.inf, .9], (m, 1))[L] / ech
    r_ = least_squares(f, np.clip(x0, lo + 1e-6, hi - 1e-6), bounds=(lo, hi), loss="soft_l1", f_scale=1.5, diff_step=1e-4, max_nfev=120); T = S0.copy(); T[L] = r_.x * ech; e = np.abs(ecarts(coins(T), Q, True)); print("avion : ecart moyen %.2f  95%% %.2f  max %.2f" % (e.mean(), np.percentile(e, 95), e.max()), "pires", np.round(Q[np.argsort(-e)[:6]]).tolist())
    for q, z in zip(S0, T): print(np.round(q, 1), "->", np.round(z, 2))
    json.dump(np.round(T, 2).tolist(), open(os.path.join(ICI, "avion.json"), "w"))
