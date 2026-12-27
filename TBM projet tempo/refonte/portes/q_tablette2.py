from cale_vrai import *
S = charge(["FUSELAGE"], {})
def pris(nom, mat=None): return np.concatenate([s["V"] for s in S if s["noeud"] == nom and (mat is None or s["mat"] == mat)])
P = pris("PORTE_CABINE_MESH", "TBM960_CABINE"); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-20; k = (n[:, 1] > .8); A = P[k].reshape(-1, 3); A = A[(A[:, 1] > .205) & (A[:, 1] < .245)]
E = np.concatenate([pris(m) for m in ("ESCALIER_MESH", "ESC_MARCHE_BAS_MESH", "ESC_MARCHE_MI_MESH", "ESC_BARRES_MESH")]).reshape(-1, 3); Q = P.reshape(-1, 3)
print("z      tablette bord libre x / bord mur x   escalier (y .05 a .20) x min   sommet escalier y")
for z in np.arange(-6.0, -5.0, .08):
    a = A[np.abs(A[:, 2] - z) < .05]; e = E[(np.abs(E[:, 2] - z) < .04) & (E[:, 1] > .05) & (E[:, 1] < .20)]; h = E[np.abs(E[:, 2] - z) < .04]
    print("%.2f   %s   %s   %s" % (z, "%.3f / %.3f" % (a[:, 0].min(), a[:, 0].max()) if len(a) else "-", "%.3f" % e[:, 0].min() if len(e) else "-", "%.3f" % h[:, 1].max() if len(h) else "-"))
