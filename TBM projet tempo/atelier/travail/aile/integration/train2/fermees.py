import ch, sys, numpy as np
sys.path[:0] = [ch.W + "travail/aile/puits/ref"]
import cams as C, cotes_aile as G
def xa(n, uv, cote=1):
    o, w = C.rayon(n, uv, cote); d0 = np.linalg.norm(np.array([45.0 * cote, -20, -156]) - o); t = np.linspace(d0 - 80, d0 + 80, 16001); X = o + t[:, None] * w; x = np.abs(X[:, 0]); v = X[:, 1] - G.y_bas(np.clip(x, 30, 200), np.clip(X[:, 2], -190, -128)); i = np.nonzero(v[:-1] * v[1:] < 0)[0]
    return X[i[0]] if len(i) else np.full(3, np.nan)
