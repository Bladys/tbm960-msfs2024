# morceaux du modele fourni, tries, dans le repere du chariot (x gauche, y haut, a avant) en millimetres, avec leur couleur
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/gpu_gb23")
from mesure import *
from PIL import Image
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
im = np.asarray(Image.open("H:/TBM 980/TBM 960/TBM projet tempo/gpu_gb23/refs/GB23_ALBD.png")); j, acc, B = lis(D + "Guinault_LOD0.glb"); p = j["meshes"][0]["primitives"][0]; X = acc(p["attributes"]["POSITION"]).astype(float); X = np.c_[-X[:, 2], X[:, 1], X[:, 0]] * 1000; I = acc(p["indices"]).reshape(-1, 3).astype(int); U = acc(p["attributes"]["TEXCOORD_0"]).astype(float)
_, inv = np.unique(np.round(X, 2), axis=0, return_inverse=True); W = inv.ravel()[I]; e = np.vstack([W[:, :2], W[:, 1:]]); n, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(W.max() + 1,) * 2), directed=False); g = l[W[:, 0]]
R = []
for k in np.unique(g):
    t = I[g == k]; V = X[t].reshape(-1, 3); q = U[t].mean(1); c = im[(q[:, 1] % 1 * 2048).astype(int) % 2048, (q[:, 0] % 1 * 2048).astype(int) % 2048]; a, b = V.min(0), V.max(0); R.append((float(np.prod(b - a + 1)), len(t), a, b, np.median(c, axis=0).astype(int)))
R.sort(key=lambda r: -r[0])
for r in R: print("%5d t  x %7.0f %7.0f  y %6.0f %6.0f  a %7.0f %7.0f   rvb %s" % (r[1], r[2][0], r[3][0], r[2][1], r[3][1], r[2][2], r[3][2], r[4]))
