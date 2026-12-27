import sys, numpy as np
sys.path[:0] = [sys.argv[1], sys.argv[2]]
import cotes_aile as G
from cotes_aile import PEAU
R = np.load(sys.argv[2] + "/racine.npy"); K = np.load(sys.argv[3] + "/karman_bord.npy")
def dist(q, a, b): d = b - a; t = np.clip(((q - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return np.linalg.norm(a + t[:, None] * d - q, axis=1).min()
a, b = R[:-1, 1:], R[1:, 1:]
P = np.unique(np.round(K.reshape(-1, 3), 4), axis=0); d = np.array([dist(p[1:], a, b) for p in P]); print("sommets du karman (contexte) / racine.npy : max %.3f moyenne %.3f" % (d.max(), d.mean())); i = np.argsort(-d)[:5]; print(np.round(P[i], 2), np.round(d[i], 3))
v = np.linspace(-60, 60, 400); S = PEAU.point(np.stack([np.full(400, -29.62), v], 1)); k = S[:, 2] > -186; d = np.array([dist(p[1:], a, b) for p in S[k]]); print("surface de l'aile a x 29.62 / racine.npy : max %.3f moyenne %.3f" % (d.max(), d.mean())); i = np.argsort(-d)[:3]; print(np.round(S[k][i], 2))
a, b = K[:, 0, 1:], K[:, 1, 1:]; d = np.array([dist(p[1:], a, b) for p in S[k]]); print("surface de l'aile a x 29.62 / polyligne du karman : max %.3f moyenne %.3f" % (d.max(), d.mean())); i = np.argsort(-d)[:8]; print(np.round(S[k][i], 2), np.round(d[i], 3))
q = P[np.argsort(P[:, 2])[::-1]][:14]; print("sommets du karman au bord d'attaque\n", np.round(q, 3))
