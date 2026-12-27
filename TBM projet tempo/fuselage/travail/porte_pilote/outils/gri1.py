from lev3 import *
f = lambda P: "(%.2f %.2f %.2f)" % tuple(P)
def sur_emb(rr, px, dec=0.0):
    o, d = rr(np.array(px, float)); d = d[0] if d.ndim > 1 else d; t = np.arange(20, 260, .01); P = o + t[:, None] * d; P = P[(P[:, 0] > 17) & (P[:, 0] < 26.5) & (P[:, 1] > 6) & (P[:, 1] < 20) & (P[:, 2] > -146) & (P[:, 2] < -114)]
    r = REL(P); g = r[2] + 1.28 + 1.432 * .88 * (r[4] + .38) + dec; ok = (r[4] > -.6) & (r[4] < 2.5); i = np.nonzero((g[:-1] * g[1:] <= 0) & ok[1:])[0]
    return (P[i[0]], float(r[4][i[0]]), float(r[2][i[0]])) if len(i) else None
for px in [(510, 497), (530, 512), (1015, 415), (990, 395), (760, 440), (770, 465), (500, 490), (1020, 405)]:
    v = sur_emb(rhc, px); print("hls grille", px, f(v[0]) + " w %.2f d %.2f" % v[1:] if v else "-")
for px in [(515, 603), (505, 598), (430, 592), (385, 588), (300, 560)]:
    v = sur_emb(r980, px); print("980 bord", px, f(v[0]) + " w %.2f d %.2f" % v[1:] if v else "-")
