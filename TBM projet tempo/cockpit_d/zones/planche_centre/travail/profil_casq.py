# -*- coding: utf-8 -*-
"""profil_casq.py : le long de mon bord haut, dans le repere du bandeau (u, v, n en mm) : hauteur de la doublure de casquette au-dessus du bord et profondeur de son retour ; peau de dessus."""
import sys, numpy as np
sys.argv = ["x"]; exec(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/jour.py", encoding="utf-8").read().split('if __name__ == "__main__":')[0])
cas = np.char.startswith(N.astype(str), "COQ"); TC = T[cas]; NC = N[cas]; th = np.arctan(.1078); nz = np.array([0, np.sin(th), -np.cos(th)])       # axe n du bandeau (vers le pilote) dans H
print("    x      v du bord | doublure : hauteur mini (mm) entre n 0 et -8 ; a n -18 ; profondeur du retour ; peau du dessus a n -18")
for x in [18.4, 18.2, 18.0, 17.8, 17.5, 17.2, 16.9, 16.7, 16.5, 16.4, 16.3, 16.2, 16.1, 16.0, 15.8, 15.6, 15.4, 15.0, 14.0, 13.0, 11, 9, 5, 0, -5, -9, -11, -13, -15, -15.6, -16.0, -16.2, -16.3, -16.4, -16.5, -16.7, -16.9, -17.2, -17.5, -17.8, -18.2]:
    i = np.abs(P[:, 0] - x).argmin(); p, nn, tt = P[i], n[i], t[i]; ta = tt.copy(); Q = (TC - p) * 25.4; s = Q @ ta; S_ = []
    for j in np.flatnonzero((s.min(1) < 0) & (s.max(1) >= 0)):
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (s[j, a] < 0) != (s[j, b] < 0): r = s[j, a] / (s[j, a] - s[j, b]); w = Q[j, a] + r * (Q[j, b] - Q[j, a]); pts.append((w @ nz, w @ np.cross(np.cross(nz, ta), nz) if False else w @ np.array([nn[0], nn[1] * np.cos(th), nn[1] * np.sin(th)])))
        if len(pts) == 2: S_.append(pts)
    S_ = np.array(S_) if S_ else np.zeros((0, 2, 2)); q = S_.reshape(-1, 2)
    def haut(z):       # hauteurs des segments a la profondeur z
        r = []
        for (a, b) in S_:
            if min(a[0], b[0]) <= z <= max(a[0], b[0]) and abs(a[0] - b[0]) > 1e-6: r.append(a[1] + (z - a[0]) / (b[0] - a[0]) * (b[1] - a[1]))
        return sorted(h for h in r if -8 < h < 60)
    dbl = [haut(z)[0] if haut(z) else 99 for z in np.arange(0, -8.1, -1)]; prof = [z for z in np.arange(-1, -45, -.5) if haut(z) and haut(z)[0] < 5]; h18 = haut(-18.0); print("%6.2f   %6.2f   | %5.2f | %s | %5.1f | %s" % (p[0], (p[1] - 19.15) * 25.4 / .994239, min(dbl), "%.2f" % h18[0] if h18 else "-", min(prof) if prof else 0, [round(h, 1) for h in h18]))
