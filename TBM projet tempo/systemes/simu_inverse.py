# -*- coding: utf-8 -*-
"""Inversion au point fixe : N1 du jeu = second ordre (w 1.38, amortissement .34, releves de fadec_K1b_inverse), helice a pas fixe (couple ~ rho n2, 17.5 % a 1907 tr/min au pas -13).
Le jeu coupe le carburant des que l'helice depasse 1925 tr/min en inversion : il faut rester dessous. Compare l'ancienne loi et la nouvelle."""
import numpy as np
NG = [42, 58.6, 71, 80.6, 84.9, 88.9, 91.9]; TQ = [.0012, .0041, .019, .08, .183, .39, .595]
def essai(ngmax, kd, amorti, th=1., droop=0., cq=17.5, J=None, tours0=1114, duree=16, app=3.):
    rt = th ** .5; rho = 1 / th; dt = 1 / 60; n1, v1, o, n = 58.6 * rt, 0., 58.6 * rt, tours0; mx = 0; H = []; ng_prec = n1; coupe = 0
    for k in range(int(duree / dt)):
        but = (58.6 + (ngmax - 9 * (th - 1) * (amorti) - 58.6)) * rt
        if droop: but -= droop * max(0, n - 1850)
        acc = np.interp(o, [58, 65, 72, 80, 90], [5, 7, 9, 8, 6]) * dt; o += min(acc, max(-13 * dt, (but - o) * min(1, app * dt)))
        cons = o - kd * (n1 - ng_prec) / dt; ng_prec = n1
        if n > 1925: coupe = 1
        if n < 1880: coupe = 0
        cible = cons if not coupe else 60.
        v1 += (1.38 ** 2 * (cible - n1) - 2 * .34 * 1.38 * v1) * dt; n1 += v1 * dt
        p = np.interp(n1 / rt, NG, TQ) * rt / 1.; qe = 100 * p * 1925 / max(n, 300) * (1 / 1.); qp = cq * rho * (n / 1907) ** 2
        n += (qe - qp) * 24.42 / JP * 9.549 * dt; H.append((k * dt, o, n1, n, qp)); 
    return np.array(H)
# inertie calee : K2, de 1534 a 1739 tr/min en 0.70 s avec N1 82.8 -> 85.1
JP = 14.
for nom, a in (("K2 : 84, sans amorti", dict(ngmax=84, kd=0, amorti=0)), ("K1 : 80.4 au pas -6.8", dict(ngmax=80.4, kd=0, amorti=0, cq=10.))):
    H = essai(**a); print("%-34s" % nom, "N1 maxi %.1f  Np maxi %.0f  fin : Np %.0f a %.0f, couple %.1f" % (H[:, 2].max(), H[:, 3].max(), H[-300:, 3].min(), H[-300:, 3].max(), H[-1, 4]))
for ng in (82.5, 83, 83.5, 84):
    for kd in (.4, .66, 1.):
        s = []
        for th in (.87, .93, 1., 1.05, 1.1, 1.14):
            H = essai(ng, kd, 1, th=th, droop=.015); s.append("%.0f/%.0f" % (H[:, 3].max(), H[-1, 3]))
        H = essai(ng, kd, 1, droop=.015); i = np.flatnonzero(H[:, 3] > .95 * H[-1, 3])[0]; print("Ng %.1f kd %.2f  Np maxi/fin selon la temperature (-37 a +55 C) : %s  | 95 %% en %.1f s, N1 maxi %.1f, couple %.1f %%" % (ng, kd, " ".join(s), H[i, 0], H[:, 2].max(), H[-1, 4]))
