import numpy as np
from mes1 import *
print("\n\n######## arc")
YC, AC, RC = -1.24, -120.03, 4.717
def cyl(im, L, r=RC):
    """intersection des rayons avec le cylindre d'axe x (dos d'ane) ; rend x mm, angle deg (0 = vertical, + vers l'arriere), et v,w"""
    o, d = rayon(im, L); A = d[:, 1] ** 2 + d[:, 2] ** 2; B = (o[1] - YC) * d[:, 1] + (o[2] - AC) * d[:, 2]; C_ = (o[1] - YC) ** 2 + (o[2] - AC) ** 2 - r * r; k = (-B - np.sqrt(np.maximum(B * B - A * C_, 0))) / A; P = o + d * k[:, None]
    return np.c_[P[:, 0] * MM, np.degrees(np.arctan2(-(P[:, 2] - AC), P[:, 1] - YC)), loc(P)[:, 1:]]
g = [(2515, 1800), (2490, 2100), (2447, 2400), (2407, 2750), (2378, 3000)]; dr = [(3243, 1812), (3238, 2100), (3222, 2400), (3195, 2700), (3170, 3000)]
pr("bord gauche dos (B) x,ang,v,w", cyl("B", g).round(1)); pr("bord droit", cyl("B", dr).round(1))
pr("fente bord g (B)", cyl("B", [(2690, 1810), (2660, 1960), (2640, 2060), (2612, 2300), (2580, 2700), (2555, 2900)]).round(1)); pr("fente bord d (B)", cyl("B", [(3060, 1830), (3050, 1960), (3035, 2060), (3012, 2300), (2990, 2700), (2975, 2900)]).round(1)); pr("fond fente", cyl("B", [(2760, 3022)]).round(1))
for n, L in dict(MAXg=[(2590, 1840), (2582, 1887)], MAXd=[(3095, 1857), (3090, 1903)], IDLEg=[(2536, 2200), (2530, 2260)], IDLEd=[(3097, 2217), (3093, 2277)], REVg=[(2484, 2795)], REVd=[(3065, 2813)]).items(): pr(n + " (B) x ang v w", cyl("B", L).round(1))
pr("IDLE g D", cyl("D", [(2437, 2596)]).round(1)); pr("REV g D", cyl("D", [(2431, 2722)]).round(1)); pr("IDLE d D", cyl("D", [(2567, 2596)]).round(1)); pr("REV d D", cyl("D", [(2569, 2722)]).round(1))
pr("fente D bas", cyl("D", [(2453, 2750), (2553, 2750), (2503, 2777)]).round(1)); pr("dos bas D", cyl("D", [(2412, 2775), (2592, 2775), (2420, 2580), (2590, 2580)]).round(1))
pr("tige au ras D", cyl("D", [(2503, 2642)]).round(1))
pr("MAX g E", cyl("E", [(3727, 2882), (3757, 2894)]).round(1))
