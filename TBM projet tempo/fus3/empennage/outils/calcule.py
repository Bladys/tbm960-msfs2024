# calcule.py <sortie.pkl> [src] : toutes les pieces de l'empennage -> maillages triangules (nom, sommets, triangles, normales lissees a 35 deg, couleur)
import sys, os, pickle, time
if len(sys.argv) > 2: os.environ["SRC_EMP"] = sys.argv[2]
from lois import *
from finitions import F as FI
COUL = {}
def coul(m):
    if m in ("fuselage_ext",): return (205, 208, 212)
    if m in ("ventre_ext", "vis_peinte"): return (150, 150, 155)
    if m in ("degivreur", "noir_brillant"): return (34, 34, 37)
    if m in ("interieur_noir", "joint_caoutchouc", "joint_noir", "caoutchouc_noir", "fond_vis", "noir_satin"): return (14, 14, 14)
    if m in ("cadmium_jaune",): return (200, 160, 60)
    if m in ("peinture_blanche", "antenne_blanche"): return (240, 240, 240)
    return (130, 130, 135)
def maille(p):
    V = p.v; key = np.round(V / 2e-5).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); T_, C = [], []
    for f, m in zip(p.f, p.m):
        for i in range(1, len(f) - 1): T_.append((inv[f[0]], inv[f[i]], inv[f[i + 1]])); C.append(coul(m))
    X = V[idx]; Tr = np.array(T_); C = np.array(C, np.uint8); n = np.cross(X[Tr[:, 1]] - X[Tr[:, 0]], X[Tr[:, 2]] - X[Tr[:, 0]]); a = np.linalg.norm(n, axis=1); ok = a > 1e-10; Tr, C, n, a = Tr[ok], C[ok], n[ok], a[ok]; u = n / a[:, None]
    # normales par coin : moyenne des faces voisines a moins de 35 degres (approximation du lissage de Blender)
    from collections import defaultdict
    par = defaultdict(list)
    for i, t in enumerate(Tr):
        for k in t: par[int(k)].append(i)
    N = np.zeros((len(Tr), 3, 3)); c35 = np.cos(np.radians(35))
    for i, t in enumerate(Tr):
        for j, k in enumerate(t):
            L = np.array(par[int(k)]); g = L[(u[L] @ u[i]) > c35]; s = n[g].sum(0); N[i, j] = s / max(np.linalg.norm(s), 1e-12)
    return dict(V=X, T=Tr, N=N, C=C, n=u)
if __name__ == "__main__":
    t = time.time(); L = E.pieces(); R = [dict(maille(d["p"]), nom=d["nom"]) for d in L]; pickle.dump(R, open(sys.argv[1], "wb")); print(sum(len(r["T"]) for r in R), "triangles en %.0f s" % (time.time() - t))
