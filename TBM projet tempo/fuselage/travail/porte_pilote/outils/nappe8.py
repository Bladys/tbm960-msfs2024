"""silhouette de la crete chant/face, calculee en coupe (chant, passage du linteau, face, arrondis), comparee aux courbes relevees sur t980, ho, dh"""
from croise3 import *
L9 = np.array(T_C, float); L9R = np.array([(183,175),(187,158),(191,140),(195,122),(200,105),(205,94),(212,80),(220,68),(228,60)], float); LH = np.array(H_R + H_C[3:], float); LD = np.array([(288,314)] + D_R[::-1][1:] + D_C[1:], float)
def tab(t, s): t = np.array(sorted(t), float); return np.interp(s, t[:, 0], t[:, 1])
_HA = Q._HA
def coupe(s, D, R, eb=None, p=None, n=None):
    """points (e, d) de la surface arrondie autour de la crete, a l'abscisse s, face a la profondeur D, arrondi R"""
    eb = tab(Q.BASE_C, s) if eb is None else eb; p = tab(Q.PENTE_C, s) if p is None else p; db = float(Q.d_bride(np.array([s]))[0]) - .02; li = np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0])
    e, d = np.meshgrid(np.arange(-3.2, 2.6, .05), np.arange(-4.4, -1.6, .05), indexing="ij"); ch = (e - eb + p * (db - d)) / np.sqrt(1 + p * p); a = np.where(-d < 2.79, np.minimum(np.interp(-d, _HA[:, 0], _HA[:, 1]) - .16, np.maximum(-d - 2.26, -.2)), -d - 2.26); ch = Q.i2(ch, e - (a * (1 - li) + np.maximum(-.93 * d - 1.49, -.2) * li), Q.R_LIN); f = Q.i2(ch, D - d, R)
    # points de la surface : changements de signe suivant e
    k = np.nonzero((f[:-1] <= 0) & (f[1:] > 0)); t = f[:-1][k] / (f[:-1][k] - f[1:][k]); E = e[:-1][k] + .05 * t; A = np.c_[E, d[:-1][k]]; k = np.nonzero((f[:, :-1] > 0) & (f[:, 1:] <= 0)); t = f[:, :-1][k] / (f[:, :-1][k] - f[:, 1:][k]); B = np.c_[e[:, :-1][k], d[:, :-1][k] + .05 * t]; Z = np.r_[A, B]; return Z[Z[:, 1] < D + 1.6]
def signe(P, L):
    """distance signee (px) de points a une ligne orientee ; positive a gauche du sens de parcours (vers l'exterieur de la porte pour nos releves)"""
    a, b = L[:-1], L[1:]; D = b - a; u = ((P[:, None] - a) * D).sum(2) / (D ** 2).sum(1); uc = np.clip(u, 0, 1); v = P[:, None] - (a + uc[..., None] * D); n = np.linalg.norm(v, axis=2); i = n.argmin(1); k = np.arange(len(P)); sg = np.sign(D[i, 0] * v[k, i, 1] - D[i, 1] * v[k, i, 0]); hors = ((i == 0) & (u[k, 0] < -.02)) | ((i == len(D) - 1) & (u[k, -1] > 1.02)); return -sg * n[k, i], hors
def ecarts(s, D, R, **k):
    q, w, _ = Q.au([s]); Z = coupe(s, D, R, **k); P = K.point(q + Z[:, :1] * w, Z[:, 1]); out = []
    for c, L in (("980", L9), ("ho", LH), ("dh", LD)): g, h = signe(pcam(c, P), L); i = g.argmax(); out.append((np.nan if h[i] else g[i], *Z[i]))
    return out
if __name__ == "__main__":
    fs = np.array(sorted(Q.FACE_S)); print("silhouette actuelle (px dehors > 0) : s, D, R | t980, ho, dh")
    for s in np.r_[np.arange(60, 66, .5), np.arange(66, 100, 1.0)]:
        D = np.interp(s, fs[:, 0], fs[:, 2]); a = float(Q.au([s])[0][0, 1]); R = np.interp(a, [-143.2, -139.5], [.72, .38]); r = ecarts(float(s), D, R); print("s %5.1f D %5.2f R %.2f | %s" % (s, D, R, "  ".join("%6.1f (e %5.2f d %5.2f)" % x for x in r)))
