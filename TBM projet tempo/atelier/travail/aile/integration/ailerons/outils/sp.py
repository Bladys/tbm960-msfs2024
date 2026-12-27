import sys; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
D = np.load(sys.argv[2]); n = "SPOILER_PLAQUE"; print(D["etats"]); M = D[n + "|m"][0]; print(M.round(4)); raw = D[n + "|v"]; v = raw @ M[:3, :3].T + M[:3, 3]
print("brut x", raw[:, 0].min(), raw[:, 0].max(), "y", raw[:, 1].min(), raw[:, 1].max(), "a", raw[:, 2].min(), raw[:, 2].max())
h = (v[:, 1] - G.y_haut(v[:, 0], v[:, 2])) * 25.4
i = np.argsort(-h)[:12]; print(np.c_[v[i].round(3), h[i].round(2)])
s = [k for k in range(len(v)) if h[k] > -3]; print(len(s)); print(np.c_[v[s].round(3), h[s].round(2)][:40])
