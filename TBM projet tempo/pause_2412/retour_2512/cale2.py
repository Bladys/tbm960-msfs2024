import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
from scipy.optimize import least_squares
d = Modele(P + "model/TBM960_COCKPIT_LOD0.gltf"); G = {}
for n, k, ma, X, I in d.morceaux():
    G.setdefault(n, []).append(X)
G = {n: np.concatenate(x) for n, x in G.items()}
def c(n): X = G[n]; return (X.min(0) + X.max(0)) / 2
for n in sorted(G):
    if n.startswith(("GAU_00", "GAU_01", "CEN_00", "CEN_0")): x = c(n) / .0254; print(n, x.round(2), end=" | ")
