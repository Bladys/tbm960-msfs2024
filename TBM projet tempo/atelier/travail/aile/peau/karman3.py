import sys, numpy as np
sys.path[:0] = [sys.argv[1], sys.argv[2]]
import cotes_aile as G
from cotes_aile import PEAU
K = np.load(sys.argv[3] + "/karman_bord.npy"); P = np.unique(np.round(K.reshape(-1, 3), 4), axis=0)
# pour chaque sommet : pied sur la section de l'aile a x 29.62 (v) et distance signee
v = np.linspace(-62, 60, 6001); S = PEAU.point(np.stack([np.full(6001, -29.62), v], 1)); N = PEAU.normale(np.stack([np.full(6001, -29.62), v], 1)); R = []
for p in P:
    d = np.linalg.norm(S[:, 1:] - p[1:], axis=1); i = int(np.argmin(d)); n = N[i, 1:] / np.linalg.norm(N[i, 1:]); R.append((v[i], float((p[1:] - S[i, 1:]) @ n), p[0], p[2], p[1]))
R = np.array(R); R = R[np.argsort(R[:, 0])]
print("   v      hauteur   x       a        y"); [print("%7.2f  %+.3f  %.3f  %.2f  %.2f" % tuple(q)) for q in R]
np.save(sys.argv[3] + "/karman_h.npy", R)
