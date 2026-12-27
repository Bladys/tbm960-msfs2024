"""qui.py vue x0 y0 x1 y1 [...] : pieces vues dans un cadre d'une vue de vues.py (pixels de l'image 1200x800)"""
from vues import *
n = sys.argv[1]; B = [tuple(map(int, sys.argv[2 + 4 * i:6 + 4 * i])) for i in range((len(sys.argv) - 2) // 4)]
S = Scene(MOD, FERME, q=64); o, v, g, so = V[n]; K = regarde(o, v, g); I, u, vv, Z = S.lance(np.ones(len(S.M), bool), K, 1200, 800, True); a, r, tg = K[3:6], K[6:9], K[9]; h = np.cross(r, a)
for b in B:
    i = I[b[1]:b[3], b[0]:b[2]]; z = Z[b[1]:b[3], b[0]:b[2]]; yy, xx = np.mgrid[b[1]:b[3], b[0]:b[2]]; ok = i >= 0; VV = a + r * (((xx + .5) / 1200 * 2 - 1) * tg * 1.5)[..., None] + h * ((1 - (yy + .5) / 800 * 2) * tg)[..., None]; VV /= np.linalg.norm(VV, axis=2, keepdims=True); X = K[:3] + VV * z[..., None]; print("cadre", b)
    for k, c in sorted(zip(*np.unique(S.M[i[ok]], return_counts=True)), key=lambda e: -e[1])[:8]:
        q = ok.copy(); q[ok] = S.M[i[ok]] == k; p = S.pieces[k]; c0 = X[q]; print("  %5.1f %%  %s / %s [%s]  x %.3f %.3f y %.3f %.3f z %.3f %.3f" % (100 * c / i.size, p["module"], p["noeud"], p["mat"], c0[:, 0].min(), c0[:, 0].max(), c0[:, 1].min(), c0[:, 1].max(), c0[:, 2].min(), c0[:, 2].max()))
