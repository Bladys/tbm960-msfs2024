# -*- coding: utf-8 -*-
"""Cameras de 07a et 07b calees ensemble sur la plaque des disjoncteurs : hauteur des tetes, decalage des noms, places ; puis lecture de la bande haute sur 07b."""
import sys, math, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from cam07b import *
U0 = np.array([-71.4, -54.9, -37.1, -19.6, -1.8, 16.5, 34.5, 52.1, 69.3, 86.9]); V0 = np.array([87.5, 62.0, 36.5, 10.9, -14.8, -40.1])
qa = lambda x, y: np.array([330 + x / 3, 60 + y / 3])
# (photo, colonne, rangee, lignes au-dessus de la derniere, x, y)
NA_ = [(6, 1, 0, 686, 52), (7, 1, .5, 880, 78), (8, 1, .5, 1068, 128), (9, 1, 0, 1265, 203), (4, 2, 0, 305, 232), (5, 2, 0, 487, 283), (6, 2, 0, 672, 336), (9, 2, 0, 1247, 490), (3, 2, .5, 125, 165), (3, 3, 0, 115, 468), (4, 3, .5, 293, 497), (5, 3, 0, 472, 570), (6, 3, 0, 655, 622), (7, 3, .5, 850, 657), (8, 3, 0, 1033, 728), (9, 3, .5, 1233, 765), (4, 4, .5, 275, 772), (5, 4, .5, 460, 825), (6, 4, .5, 640, 880), (7, 4, .5, 825, 925), (8, 4, .5, 1018, 990), (9, 4, .5, 1215, 1045), (4, 5, 0, 272, 1058), (3, 5, .5, 103, 990)]
TA_ = [(3, 1, 60, 62), (4, 1, 243, 115), (5, 1, 428, 163), (6, 1, 612, 212), (7, 1, 802, 265), (8, 1, 995, 317), (9, 1, 1190, 370), (9, 0, 1208, 77), (8, 0, 1010, 20), (3, 2, 50, 340), (4, 2, 232, 388), (5, 2, 415, 440), (6, 2, 607, 505), (9, 2, 1172, 655), (3, 3, 43, 620), (4, 3, 220, 670), (6, 3, 585, 780), (7, 3, 765, 830), (8, 3, 962, 893), (9, 3, 1163, 953), (3, 4, 33, 892), (4, 4, 212, 947), (5, 4, 392, 1003), (6, 4, 572, 1060)]
NB_ = [(4, 0, 0, 80, 658), (9, 0, .5, 843, 850), (5, 1, 0, 210, 925), (6, 1, 0, 357, 967), (4, 1, .5, 65, 868), (7, 1, .5, 514, 992), (8, 1, .5, 660, 1035)]
TB_ = [(4, 0, 16, 778), (5, 0, 163, 823), (6, 0, 314, 864), (7, 0, 467, 907), (8, 0, 619, 950), (9, 0, 776, 1002), (5, 1, 147, 1054), (6, 1, 294, 1094)]
pt = lambda u, v, n: np.array([PL.p(a, b, c) for a, b, c in zip(u, v, np.broadcast_to(n, len(u)))])
def unpack(p): return p[:7], p[7:14], p[14], p[15], p[16], p[17:27], p[27:33]
def res2(p):
    ca, cb, h, dn, il, U, V = unpack(p); r = []
    for c, N, T, f in ((ca, NA_, TA_, qa), (cb, NB_, TB_, q)):
        N = np.array(N, float); T = np.array(T, float); i, j = N[:, 0].astype(int), N[:, 1].astype(int); r.append((proj(c, pt(U[i], V[j] + dn + N[:, 2] * il, 0)) - np.array([f(x, y) for x, y in N[:, 3:]])).ravel()); i, j = T[:, 0].astype(int), T[:, 1].astype(int); r.append((proj(c, pt(U[i], V[j], h)) - np.array([f(x, y) for x, y in T[:, 2:]])).ravel())
    r += [(U - U0) / 1.0, (V - V0) / 1.0, [(ca[6] - cb[6]) / 100, (il - 3.7) / .3]]; return np.concatenate(r)
if __name__ == "__main__":
    cb = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/cam07b.npy"); best = None
    for f in (1100, 1800):
        for cap in (0, 30):
            for site in (0, 30):
                N = np.array(NA_, float); X = pt(U0[N[:, 0].astype(int)], V0[N[:, 1].astype(int)] + 8.7 + N[:, 2] * 3.7, 0); Z = np.array([qa(x, y) for x, y in N[:, 3:]]); s = least_squares(lambda c: (proj(c, X) - Z).ravel(), depart(420, cap, site, 15, f), loss="soft_l1", f_scale=3, max_nfev=100)
                if best is None or s.cost < best.cost: best = s; print("07a seule %.1f" % s.cost, "f %.0f" % s.x[6], flush=True)
    s = least_squares(res2, np.r_[best.x, cb[:7], 13, 8.7, 3.7, U0, V0], loss="soft_l1", f_scale=1.5, max_nfev=300, x_scale=np.r_[np.tile([1, 1, 1, .1, .1, .1, 300], 2), np.ones(19)]); p = s.x; ca, cb, h, dn, il, U, V = unpack(p); r = res2(p); n = 2 * (len(NA_) + len(TA_) + len(NB_) + len(TB_)); print("cout %.1f, ecart type %.2f px, max %.1f" % (s.cost, r[:n].std(), np.abs(r[:n]).max())); print("f a %.0f b %.0f ; tete %.2f mm ; nom %.2f ; interligne %.2f" % (ca[6], cb[6], h, dn, il)); print("U", U.round(1)); print("V", V.round(1)); np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/cam07ab.npy", p)
    J = s.jac; C = np.linalg.pinv(J.T @ J) * max(1, 2 * s.cost / (len(r) - len(p))); print("incertitudes : tete ±%.2f nom ±%.2f f ±%.0f" % (C[14, 14] ** .5, C[15, 15] ** .5, C[6, 6] ** .5)); print("cameras (plaque)", PL.uv(ca[:3]).round(0) if hasattr(PL.uv(ca[:3]), "round") else PL.uv(ca[:3]), np.round(PL.uv(cb[:3]), 0))
