# morceaux relies dont le volume signe est negatif (retournes) ou dont une partie des faces regarde vers l'interieur, zone du pied de derive ; couleur derriere
import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from rast import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
S = [o for o in charge(("TBM960_FUSELAGE_LOD0",)) if o["nom"] == "FUSELAGE_MESH" and o["mat"] == "TBM960_EMPENNAGE"]; o = S[0]; v = o["v"]; idx = o["idx"]
k = np.round(v / .0008).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); t = inv[idx]; n = inv.max() + 1
c, lab = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(n, n)), directed=False); L = lab[t[:, 0]]
P3 = v[idx]; f = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); im = tex(o["img"]); uv = o["uv"][idx].mean(1); col = im[(uv[:, 1] * im.shape[0]).astype(int) % im.shape[0], (uv[:, 0] * im.shape[1]).astype(int) % im.shape[1]]
c_ = P3.mean(1); z = (np.abs(c_[:, 0]) > 3.8) & (np.abs(c_[:, 0]) < 4.8) & (c_[:, 1] > 28) & (c_[:, 1] < 29.6) & (c_[:, 2] < -314) & (c_[:, 2] > -345)
for l in np.unique(L[z]):
    m = L == l; q = P3[m]; o0 = q.mean((0, 1)); vol = np.einsum("ij,ij->i", q[:, 0] - o0, np.cross(q[:, 1] - o0, q[:, 2] - o0)).sum() / 6
    print("morceau", l, "faces", int(m.sum()), "boite", q.min((0, 1)).round(2).tolist(), q.max((0, 1)).round(2).tolist(), "volume signe %.3f" % vol, "couleur", col[m].mean(0).round().tolist())
# normales du sommet contre face
nn = o["n"][idx].mean(1); d = np.einsum("ij,ij->i", nn, f) / np.maximum(np.linalg.norm(f, axis=1) * np.linalg.norm(nn, axis=1), 1e-12); m = z & (d < 0); print("faces dont la normale peinte s'oppose a la face :", int(m.sum()), "sur", int(z.sum()))
