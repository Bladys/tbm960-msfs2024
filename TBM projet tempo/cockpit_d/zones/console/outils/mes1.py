import numpy as np
from photos import *
MM = 25.4
s = .1642; nd = np.array([0, 1, -s]) / np.hypot(1, s)
def deck(im, L, h=0.):
    p0 = np.array([0, 2.24, -120.]) + h * nd; return sur_plan(im, L, p0, nd)
def loc(P):
    """H -> (x, v, w) : v vers le nez le long du dessus depuis a=-120, w au-dessus, en mm"""
    P = np.atleast_2d(P) - np.array([0, 2.24, -120.]); f = np.array([0, s, 1]) / np.hypot(1, s); return np.c_[P[:, 0], P @ f, P @ nd] * MM
pr = lambda t, P: print("%-34s" % t, np.round(P, 2).tolist())
print("== contour du couvercle, dessus (D, h=0), local mm")
L = [(2273, 2373), (2265, 2481), (2250, 2560), (2237, 2640), (2234, 2690), (2241, 2720), (2255, 2750), (2275, 2775), (2300, 2793), (2400, 2793), (2600, 2793), (2680, 2793), (2705, 2783), (2735, 2755), (2760, 2720), (2768, 2690), (2763, 2640), (2750, 2560), (2742, 2481)]
pr("dessus h0", loc(deck("D", L)).round(1)[:, :2])
print("== couture (D, h=-.33)")
L = [(2232, 2690), (2240, 2735), (2255, 2768), (2275, 2795), (2300, 2815), (2500, 2817), (2680, 2817), (2712, 2800), (2745, 2755), (2768, 2700)]
pr("couture", loc(deck("D", L, -.33)).round(1)[:, :2])
print("== flanc E, plan x=4.05 : y, a")
L = [(2410, 2962), (2410, 3850), (3090, 4285), (3700, 4340), (2435, 2980), (2885, 2845), (2905, 3280)]
for x in (3.95, 4.1): pr("x=%.2f" % x, sur_plan("E", L, [x, 0, 0], [1, 0, 0])[:, 1:])
print("== couture lèvre E (x=4.05): y,a", sur_plan("E", [(2885, 2845), (3000, 2880), (3200, 2965), (3400, 3060), (3600, 3150), (3750, 3190)], [4.05, 0, 0], [1, 0, 0])[:, 1:].round(2).tolist())
print("== molette E, plan x=3.75 : bord")
L = [(3095, 2806), (3150, 2802), (3200, 2803), (3250, 2812), (3300, 2829), (3350, 2855), (3400, 2890), (3450, 2938), (3500, 3000), (3540, 3055)]
for x in (3.6, 3.75):
    Q = sur_plan("E", L, [x, 0, 0], [1, 0, 0])[:, 1:]; A = np.c_[2 * Q, np.ones(len(Q))]; k = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)[0]; r = np.sqrt(k[2] + k[0] ** 2 + k[1] ** 2); print("x %.2f centre y %.2f a %.2f rayon %.3f in (%.1f mm) ecarts mm" % (x, k[0], k[1], r, r * MM), ((np.hypot(*(Q - k[:2]).T) - r) * MM).round(1).tolist())
    pr(" creux", sur_plan("E", [(3200, 2857), (3323, 2904), (3432, 2994)], [x, 0, 0], [1, 0, 0])[:, 1:])
print("== dos d'ane de la manette, arete gauche haute dans E, plan x")
L = [(3400, 2866), (3450, 2858), (3500, 2853), (3550, 2852), (3600, 2855), (3650, 2863), (3700, 2877), (3750, 2894), (3800, 2920), (3850, 2950), (3900, 2990), (3925, 3015), (3950, 3048), (3975, 3095), (3990, 3128)]
for x in (1.3, 1.4):
    Q = sur_plan("E", L, [x, 0, 0], [1, 0, 0]); A = np.c_[2 * Q[:, 1:], np.ones(len(Q))]; k = np.linalg.lstsq(A, (Q[:, 1:] ** 2).sum(1), rcond=None)[0]; r = np.sqrt(k[2] + k[0] ** 2 + k[1] ** 2); print("x %.2f centre y %.2f a %.2f rayon %.3f in (%.1f mm) ecarts mm" % (x, k[0], k[1], r, r * MM), ((np.hypot(*(Q[:, 1:] - k[:2]).T) - r) * MM).round(1).tolist())
    pr(" profil local v,w mm", loc(Q)[:, 1:].round(1))
