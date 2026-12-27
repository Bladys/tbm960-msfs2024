import numpy as np
def nuage(tri, pas, graine=0):
    e = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; n = np.maximum(1, np.ceil(e / pas ** 2)).astype(int); k = np.repeat(np.arange(len(tri)), n); r = np.random.default_rng(graine).random((len(k), 2)); s = np.sqrt(r[:, 0]); w = np.c_[1 - s, s * (1 - r[:, 1]), s * r[:, 1]]; return np.einsum("pk,pkc->pc", w, tri[k]), k
