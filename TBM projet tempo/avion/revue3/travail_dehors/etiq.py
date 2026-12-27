import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from trait import *
for n, mt, w, uv, idx, no in prims(mat="TBM960_ETIQUETTES"):
    I = image(mt); H, L = I.shape[:2]; c = w[idx].mean(1)
    for nom, p in (("fleche g", (25.55, 3.58, -74.28)), ("fleche d", (-25.55, 3.58, -74.28))):
        d = np.linalg.norm(c - np.array(p), axis=1); j = np.where(d < .6)[0]
        if len(j):
            q = uv[idx[j]]; u0, v0 = q.reshape(-1, 2).min(0); u1, v1 = q.reshape(-1, 2).max(0); Z = I[int(v0 * H):int(v1 * H) + 1, int(u0 * L):int(u1 * L) + 1].reshape(-1, 3); k = np.argsort(Z[:, 0].astype(int) - Z[:, 2])[-5:]; print(n, nom, len(j), "tri ; couleurs les plus jaunes", Z[k].tolist())
