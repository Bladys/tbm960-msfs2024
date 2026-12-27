import numpy as np
from cam330n import Pn, Rn, p330
z = np.load("c330.npz"); print(Pn.round(4)); print(np.abs(Rn - z["R"]).max(), z["pos"], z["f"], z["cx"], z["cy"])
def pz(P): X = (np.atleast_2d(P) - z["pos"]) @ z["R"].T; return np.stack([z["cx"] + z["f"] * X[:, 0] / X[:, 2], z["cy"] + z["f"] * X[:, 1] / X[:, 2]], 1)
P = np.array([[23.3, 20.0, -123.5], [23.5, 12.5, -117.0], [24.5, -9.7, -118.0]]); print(p330(P).round(1), pz(P).round(1))
