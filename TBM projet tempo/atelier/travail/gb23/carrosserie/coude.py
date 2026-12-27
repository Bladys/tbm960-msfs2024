# -*- coding: utf-8 -*-
"""tube avant du châssis (axe recopié de pieces_gb23_chassis.cadre) face au flanc et au plan du bandeau de mon capot : distances et rayon balayé"""
import math, numpy as np
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def chemin(P, R, pas=6.0):
    P = [np.asarray(q, float) for q in P]; out = [P[0]]
    for i in range(1, len(P) - 1):
        r = R[i - 1]; b = P[i]; u, v = P[i - 1] - b, P[i + 1] - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; ang = math.acos(np.clip(u @ v, -1, 1)); d = min(r / math.tan(ang / 2), .49 * lu, .49 * lv); r = d * math.tan(ang / 2); o = b + unit(u + v) * r / math.sin(ang / 2); e0, e1 = (b + u * d - o) / r, (b + v * d - o) / r; tot = math.pi - ang; n = max(1, math.ceil(math.degrees(tot) / pas - .01)); out += [o + r * (math.sin(tot * (1 - k / n)) * e0 + math.sin(tot * k / n) * e1) / math.sin(tot) for k in range(n + 1)]
    return np.array(out + [P[-1]])
a_obl = lambda h: 381.6 + .3103 * (h - 147); g = [(60.8, 255.0, 515.0), (213, 255, a_obl(255)), (213, 147, a_obl(147)), (213, 147, 0)]; Q = chemin(g, [50.0, 31.0]); D = np.concatenate([np.linspace(Q[i], Q[i + 1], max(2, int(np.linalg.norm(Q[i + 1] - Q[i]) / 1.0)), endpoint=False) for i in range(len(Q) - 1)])
O = np.array([603.0, 92.0])
print("coude, axe :"); print(np.round(Q[1:10], 1))
# rayon minimal du tube vu de la charnière, dans la tranche x de la tôle du flanc
for x in (216.5, 217.2, 218.0):
    w = 14.0 ** 2 - (D[:, 0] - x) ** 2; k = w > 0; r = np.hypot(D[k, 2] - O[1], D[k, 1] - O[0]) - np.sqrt(w[k]); i = r.argmin(); print("x %.1f : rayon mini du tube %.1f au point d'axe" % (x, r[i]), np.round(D[k][i], 1))
d = lambda P: np.linalg.norm(D - np.asarray(P, float), axis=1).min() - 14.0
print("jeu du bord du flanc sur l'arc R 476 :", [(h, round(92 + math.sqrt(476 ** 2 - (603 - h) ** 2), 1), round(min(d((x, h, 92 + math.sqrt(476 ** 2 - (603 - h) ** 2))) for x in (216.5, 218)), 1)) for h in (171, 190, 205, 220, 230, 240, 248.8)])
print("bord a 410 :", [(h, round(min(d((x, h, 410)) for x in (216.5, 218)), 1)) for h in (248.8, 255, 262, 269, 275)])
H, I = np.array([218, 275, 410.]), np.array([55.2, 275, 532.5]); e = unit(I - H); n = np.array([e[2], 0, -e[0]]); n = n if n[0] > 0 else -n
print("plan du bandeau : hauteur minimale où la tôle garde 2,5 mm au tube (faces 0 et -1,5)")
for s in range(0, 205, 10):
    q = H + e * s; L = [h for h in np.arange(240, 300, .5) if min(d((q[0], h, q[2])), d((q[0] - 1.5 * n[0], h, q[2] - 1.5 * n[2]))) >= 2.5]; hs = [h for h in L if all(min(d((q[0], z, q[2])), d((q[0] - 1.5 * n[0], z, q[2] - 1.5 * n[2]))) >= 2.5 for z in np.arange(h, 300, .5))]; print("  s %3d x %.1f a %.1f : h mini %s ; dessus du tube sous l'axe du joint (retrait 6,2) %.1f" % (s, q[0], q[2], min(hs) if hs else None, max([z for z in np.arange(240, 275, .25) if d((q[0] - 6.2 * n[0], z, q[2] - 6.2 * n[2])) < 0] or [0])))
