"""bord visible de l'ouverture de la glace sur t980 : ecart w a la glace pour plusieurs profondeurs"""
from pts25 import *
PX = [(202, 220), (203.5, 210), (205.5, 200), (209.5, 182), (213, 170), (217.5, 160), (221, 151.5), (226, 149.3), (240, 150), (260, 151.8), (280, 153.8), (300, 156), (309, 157.5), (315, 163), (322, 176), (330, 192), (338, 209)]
def sv(q): return float(Q.LV0[((q[None] - Q.CV0) ** 2).sum(1).argmin()])
for px in PX:
    o, r = ray2("980", px); t = np.arange(30, 120, .02); P = o + t[:, None] * r; R = REL(P); L = []
    for d in (-.40, -.65, -.9, -1.12, -1.38, -2.0, -2.6, -3.0):
        k = np.abs(R[2] - d); k[np.abs(R[4]) > 4] = 9; i = k.argmin(); L.append("%5.2f" % R[4, i] if k[i] < .05 else "  -  ")
        if d == -1.12: s = sv(R[:2, i]) if k[i] < .05 else -1
    print("px (%.0f,%.0f) s_v %5.1f  w a d -.40 -.65 -.90 -1.12 -1.38 -2.0 -2.6 -3.0 : %s" % (*px, s, " ".join(L)))
print("levre actuelle (s, w a 1,38)", [(s, round(l, 2)) for s, l, m, c in Q.LEVRE if 24 < s < 66])
