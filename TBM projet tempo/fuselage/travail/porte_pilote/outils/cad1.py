"""ecart entre l'habillage clair et la paroi du cadre, par leurs vraies stations : positif = l'habillage passe devant"""
from pts25 import *
import inspect
zc = Q.pas_s(Q.s_y(Q.Y_CLAIR_AR, True), Q.S_RECEPT[0] - Q.DEMI_REC, pas=2.6, tol=.02, fin=.55); s = Q.pas_s(pas=3.4, tol=.02, plus=[], fin=.55); print("cadre avant", len(s), end=" "); s = np.sort(np.r_[s[(s < zc[2] - .3) | (s > zc[-1] - .1)], zc[2:-1]]); print("apres", len(s), "plus petit pas %.3f" % np.diff(s).min(), "\nhabillage", zc.round(2))
P0 = Q.habit(s)[:, 0]; gc = .012 + .3 * np.maximum(P0[:, 0] + .02, 0); D0 = -.10 - 1.13 * Q.ch(s); H = Q.habit(zc)
def lin(st, A, v): i = np.clip(np.searchsorted(st, v) - 1, 0, len(st) - 2); u = ((v - st[i]) / (st[i + 1] - st[i])); return A[i] * (1 - u) + A[i + 1] * u
for v in np.arange(zc[0] + .3, zc[-1], .7):
    h = lin(zc, H, v); p0, g, d0 = lin(s, P0, v), lin(s, gc, v), lin(s, D0, v); e = []
    for d in np.linspace(h[0, 1], p0[1] - .07, 4): ca = np.interp(-d, [-(d0 - .44), -(p0[1] - .07)], [-.005, p0[0] + g]); ha = np.interp(-d, -h[:7, 1], h[:7, 0]); e.append(ca - ha)
    print("s %5.1f " % v, " ".join("%6.3f" % x for x in e))
