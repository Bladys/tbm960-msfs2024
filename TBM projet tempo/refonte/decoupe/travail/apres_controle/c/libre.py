# places ou un oeil peut reellement aller : vide relie a l'allee de la cabine ou au ciel, a 1,5 cm au moins de toute face
from raster import *
from campagne import ETATS
PAS = .015; LO = np.array((-1.6, -1.6, -11.0)); HI = np.array((1.9, 2.0, -.9))
def grille(s):
    n = np.ceil((HI - LO) / PAS).astype(int) + 1
    occ = np.zeros(n, bool)
    X = s.X
    X = X[((X.max(1) > LO) & (X.min(1) < HI)).all(1)]
    L = np.linalg.norm(X - np.roll(X, 1, 1), axis=2).max(1)
    k = np.maximum(1, np.ceil(L / (PAS * .6)).astype(int))
    for v in np.unique(k):
        T = X[k == v]; a, b = np.meshgrid(np.arange(v + 1), np.arange(v + 1)); m = a + b <= v; a = a[m] / v; b = b[m] / v
        W = np.stack([1 - a - b, a, b], 1)
        for c in range(0, len(T), max(1, 400000 // len(W))):
            P = np.einsum("kj,tjc->tkc", W, T[c:c + max(1, 400000 // len(W))]).reshape(-1, 3)
            i = np.floor((P - LO) / PAS).astype(int); i = i[((i >= 0) & (i < n)).all(1)]
            occ[i[:, 0], i[:, 1], i[:, 2]] = True
    return occ
def inonde(libre, seeds):
    vu = np.zeros(libre.size, bool); L = libre.ravel(); n = libre.shape
    steps = (n[1] * n[2], n[2], 1)
    f = np.array([s for s in seeds if L[s]], np.int64); vu[f] = True
    while len(f):
        nx = []
        for st in steps:
            for d in (st, -st):
                g = f + d; g = g[(g >= 0) & (g < L.size)]; g = g[L[g] & ~vu[g]]; g = np.unique(g); vu[g] = True; nx.append(g)
        f = np.concatenate(nx)
    return vu.reshape(n)
def atteignable(etat):
    s = Scene(refg(), ETATS[etat]); occ = grille(s)
    g = occ.copy()
    for ax in range(3):
        for d in (1, -1): g |= np.roll(occ, d, ax)
    free = ~g
    def idx(p):
        i = np.floor((np.array(p) - LO) / PAS).astype(int); return np.ravel_multi_index(tuple(i), free.shape)
    dedans = inonde(free, [idx(p) for p in [(0, .3, -4.5), (0, .5, -4.0), (.0, .4, -5.6), (0, .4, -3.6)]])
    dehors = inonde(free, [idx(p) for p in [(-1.5, 1.9, -1.0), (1.85, -1.5, -10.9)]])
    return dedans, dehors
def ou(v, p):
    i = np.floor((np.array(p) - LO) / PAS).astype(int)
    if ((i < 0) | (i >= v.shape)).any(): return True
    return bool(v[tuple(i)])
