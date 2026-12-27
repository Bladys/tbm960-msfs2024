"""Projection des images video calees : px(vue, points H) -> pixels de l'image png ; rayon(vue, u, v) -> (origine, direction) en repere H etire ; croise(vue, u, v, axe, valeur) : point du modele sur le rayon ou x, y ou s vaut valeur."""
import json, numpy as np
D = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils/video_moteur/cameras.json")); CAM, VUES = D["cameras"], D["vues"]
def vraie(P): P = np.atleast_2d(np.asarray(P, float)).copy(); s = -3.85 - P[:, 2]; P[:, 2] = -3.85 - ((s - 31.6) / .967 + 31.53); return P
def modele(P): P = np.atleast_2d(np.asarray(P, float)).copy(); s = -3.85 - P[:, 2]; P[:, 2] = -3.85 - ((s - 31.53) * .967 + 31.6); return P
def _cam(v): c = CAM[v.rstrip("dg")]; return np.array(c["R"]), np.array(c["C"]), c["f"], c["cx"], c["cy"], c["k1"]
def brut(v, P):
    R, C, f, cx, cy, k = _cam(v); X = (vraie(P) - C) @ R.T; x, y = X[:, 0] / X[:, 2], X[:, 1] / X[:, 2]; r = x * x + y * y; g = 1 + k * r; return np.c_[cx + f * x * g, cy + f * y * g], X[:, 2]
def png(v, P):
    q = VUES[v]; X, z = brut(q["cam"], P); return (X - (q["x0"], q["y0"])) * q["k"]
def rayon(v, u, w):
    """Origine et direction (repere H etire, celui de la camera) du pixel (u, w) de l'image png."""
    q = VUES[v]; R, C, f, cx, cy, k = _cam(q["cam"]); a, b = (u / q["k"] + q["x0"] - cx) / f, (w / q["k"] + q["y0"] - cy) / f
    for _ in range(4): r = a * a + b * b; g = 1 + k * r; a, b = ((u / q["k"] + q["x0"] - cx) / f) / g, ((w / q["k"] + q["y0"] - cy) / f) / g
    return C, R.T @ np.array([a, b, 1.0])
def croise(v, u, w, axe, val):
    """Point du modele (x, y, s) sur le rayon du pixel, ou l'axe 'x', 'y' ou 's' vaut val."""
    C, d = rayon(v, u, w); i = "xys".index(axe); c = (val if i < 2 else vraie([[0, 0, -3.85 - val]])[0, 2]); t = (c - C[i]) / d[i]; P = modele([C + t * d])[0]; return np.array([P[0], P[1], -3.85 - P[2]])
def deux(v1, u1, w1, v2, u2, w2):
    """Point du modele le plus proche des deux rayons et ecart entre eux."""
    (A, a), (B, b) = rayon(v1, u1, w1), rayon(v2, u2, w2); a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); M = np.array([[a @ a, -a @ b], [a @ b, -b @ b]]); t = np.linalg.solve(M, [(B - A) @ a, (B - A) @ b]); p, q = A + a * t[0], B + b * t[1]; P = modele([(p + q) / 2])[0]; return np.array([P[0], P[1], -3.85 - P[2]]), float(np.linalg.norm(p - q))
def suit(v1, L1, v2, L2, pas=6):
    """Deux traces du meme cable sur deux images -> points 3D (x, y, s, ecart) : chaque point de la premiere cherche son rayon jumeau le long de la seconde."""
    f = lambda L, p: np.concatenate([np.array(a, float) + (np.array(b, float) - np.array(a, float)) * np.arange(0, 1, p / max(np.hypot(*(np.array(b, float) - np.array(a, float))), 1e-6))[:, None] for a, b in zip(L[:-1], L[1:])] + [np.array([L[-1]], float)])
    A, B = f(L1, pas), f(L2, 1.0); out = []
    for a in A:
        r = [deux(v1, *a, v2, *b) for b in B]; k = int(np.argmin([e for _, e in r])); out.append((*r[k][0], r[k][1], *a, *B[k], k in (0, len(B) - 1)))
    return out
