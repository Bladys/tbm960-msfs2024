"""coin et bas avant : silhouettes ho / dh de chaque coupe (partie foncee ou claire), et place dans n330"""
from nappe8 import *
LHA = np.array(H_C[2:] + [(552, 728), (560, 750)], float); LDA = np.array(D_C[1:] + [(377, 756)], float); fs = np.array(sorted(Q.FACE_S)); A = np.load("ajuste8.npy")
def une(s, D, R, de, clair):
    db = float(Q.d_bride(np.array([s]))[0]) - .02; p = tab(Q.PENTE_C if clair else Q.PENTE_F, s) - de / (db - D); eb = tab(Q.BASE_C if clair else Q.BASE_F, s); q, w, _ = Q.au([s]); Z = coupe(s, D, R, eb=eb, p=p); P = K.point(q + Z[:, :1] * w, Z[:, 1]); o = []
    for c, L in (("ho", LHA), ("dh", LDA)):
        px = pcam(c, P); i = px[:, 0].argmax(); y = px[i, 1]; j = np.interp(y, *(lambda M: (M[M[:, 1].argsort()][:, 1], M[M[:, 1].argsort()][:, 0]))(L)); o.append((px[i, 0] - j, *px[i], *Z[i]))
    i = (Z[:, 0] * .7 - Z[:, 1] * .7).argmax(); o.append((*pcam("330", P[i:i + 1])[0], *Z[i], P[i, 1])); return o
for s in np.arange(94, 113, 1.0):
    D0 = np.interp(s, fs[:, 0], fs[:, 2]); y = float(K.point(Q.au([s], -1.5)[0], -3.5)[0, 1]); cl = y > 7.6; R = .38 if cl else .25; r = une(s, D0, R, 0.0, cl)
    print("s %5.1f y %5.1f %s D %5.2f | ho %+5.1f a (%.0f,%.0f) ed (%.2f %.2f) | dh %+5.1f a (%.0f,%.0f) ed (%.2f %.2f) | 330 (%.0f,%.0f) ed (%.2f %.2f) y %.1f" % (s, y, "C" if cl else "F", D0, *r[0], *r[1], *r[2]))
