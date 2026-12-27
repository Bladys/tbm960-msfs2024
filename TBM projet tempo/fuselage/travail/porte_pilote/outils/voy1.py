from croise3 import *
for px in [(x, 190) for x in range(182, 212, 3)]:
    o, r = ray2("980", px); t = np.arange(40, 95, .01); P = o + t[:, None] * r; R = REL(P); ok = (np.abs(R[3]) < 4) & (P[:, 0] > 14.2) & (P[:, 0] < 27); f = np.where(ok, Q.f_haut(P), 9); k = np.nonzero(f <= 0)[0]
    if len(k): p = P[k[0]]; n = np.array([(Q.f_haut((p + v)[None]) - Q.f_haut((p - v)[None]))[0] for v in np.eye(3) * .05]); n /= np.linalg.norm(n); print(px, p.round(3), "s e d", s_ex(p), REL(p[None])[[3, 2], 0].round(2), "n", n.round(3), "angle a la visee", round(float(np.degrees(np.arccos(abs(n @ r)))), 1))
