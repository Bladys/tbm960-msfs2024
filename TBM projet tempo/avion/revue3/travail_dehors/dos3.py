# joint noir du pied de derive : sens des faces le long de a, et couleur de ce que l'on voit derriere
import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from rast import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
o = [o for o in charge(("TBM960_FUSELAGE_LOD0",)) if o["nom"] == "FUSELAGE_MESH" and o["mat"] == "TBM960_EMPENNAGE"][0]; v = o["v"]; idx = o["idx"]
_, inv = np.unique(np.round(v / .0008).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); t = inv[idx]; n = inv.max() + 1; _, lab = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(n, n)), directed=False); L = lab[t[:, 0]]
P3 = v[idx]; c = P3.mean(1); f = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); ar = np.linalg.norm(f, axis=1) / 2; u = f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
for s in (1, -1):
    z = (c[:, 0] * s > 3.8) & (c[:, 0] * s < 4.6) & (c[:, 1] > 27.5) & (c[:, 1] < 30.7) & (c[:, 2] < -303); cand = [l for l in np.unique(L[z]) if 100 < (L == l).sum() < 200]
    for l in cand:
        m = L == l
        for a0, a1 in ((-302, -306), (-306, -310), (-310, -314), (-314, -318), (-318, -322), (-322, -326), (-326, -330), (-330, -334), (-334, -338), (-338, -344)):
            g = m & (c[:, 2] <= a0) & (c[:, 2] > a1); ext = c[:, 0] * s
            if g.any():
                me = np.median(c[g][:, 0] * s); h = g & (ext > me); print("cote", s, "a", a0, a1, "faces", int(g.sum()), "moitie dehors : nx*cote moyen (pondere) %.2f" % ((u[h][:, 0] * s * ar[h]).sum() / ar[h].sum()), "moitie dedans %.2f" % ((u[g & ~h][:, 0] * s * ar[g & ~h]).sum() / ar[g & ~h].sum()))
