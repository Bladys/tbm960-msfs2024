from cam import *
from scipy.optimize import least_squares
def pts(m, motif="", temps=None, mat=None): return np.concatenate([X for n, k, ma, X, I in Modele(PROJET + "model/TBM960_%s_LOD0.gltf" % m).morceaux(temps) if motif in n and "COL" not in n and (mat is None or mat in ma.get("name", ""))])
A = pts("AILE_GAUCHE", "AILES_G_MESH", mat="TBM960_AILE"); A = A[A[:, 0] > 5.9]
ext = lambda X, f: X[np.argmax(f(X))]
print("winglet haut avant", ext(A, lambda X: X[:, 1] * 3 + X[:, 2]).round(3), "haut arriere", ext(A, lambda X: X[:, 1] * 3 - X[:, 2]).round(3), "avant", ext(A, lambda X: X[:, 2]).round(3), "bas arriere", ext(A, lambda X: -X[:, 2]).round(3))
H = A[A[:, 1] > .5]; print("haut : z", H[:, 2].min().round(3), H[:, 2].max().round(3), "y max", H[:, 1].max().round(3))
top = A[A[:, 1] > A[:, 1].max() - .03]; print("sommet", top.min(0).round(3), top.max(0).round(3))
