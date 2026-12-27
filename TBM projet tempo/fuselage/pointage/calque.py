"""Projection de courbes 3D (repere H) sur les photos calees, et retour photo -> surface. calque(photo, courbes, cadre, sortie)."""
import os, sys, numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, "..", "src"))
from faisceau import Rot, TAILLE
Z = np.load(os.path.join(ICI, "faisceau.npz"), allow_pickle=True); CAM = {str(k): Z["C"][i] for i, k in enumerate(Z["photos"])}
_P = os.path.join(ICI, "cameras_plus.json")
if os.path.exists(_P):
    import json
    CAM.update({k: np.array(v) for k, v in json.load(open(_P)).items()})
def proj(photo, X):
    q = CAM[photo]; W = TAILLE[photo]; X = np.asarray(X, float).reshape(-1, 3); f = np.exp(q[0]) * 1000; Xc = Rot.from_rotvec(q[1:4]).as_matrix() @ (X - q[4:7]).T; u = Xc[:2] / Xc[2]; r2 = (u ** 2).sum(0); u = u * (1 + q[7] * r2); return np.stack([W[0] / 2 + f * u[0], W[1] / 2 + f * u[1]], 1)
def rayon(photo, P):
    """origine et directions des rayons visuels (distorsion inversee)."""
    q = CAM[photo]; W = TAILLE[photo]; P = np.asarray(P, float).reshape(-1, 2); f = np.exp(q[0]) * 1000; d = np.stack([(P[:, 0] - W[0] / 2) / f, (P[:, 1] - W[1] / 2) / f], 1); u = d.copy()
    for _ in range(12): u = d / (1 + q[7] * (u ** 2).sum(1))[:, None]
    D = np.c_[u, np.ones(len(u))] @ Rot.from_rotvec(q[1:4]).as_matrix(); return q[4:7], D / np.linalg.norm(D, axis=1)[:, None]
def sur_surface(photo, P, R, t0=None):
    """premiere intersection des rayons avec la surface R(theta, a) (fonction vectorisee) ; nan si le rayon passe a cote."""
    from surface_fuselage import YC
    o, D = rayon(photo, P); n = len(D); t = np.linspace(0, 1, 420); L = np.linalg.norm(o - np.array([0, 0, -190.0])); lo = max(10.0, L - 330); tt = lo + t * 660
    X = o + D[:, None, :] * tt[None, :, None]; yc = YC(np.clip(X[..., 2], -404, -60)); r = np.hypot(X[..., 0], X[..., 1] - yc); th = np.arctan2(np.abs(X[..., 0]), X[..., 1] - yc); ok = (X[..., 2] < -60) & (X[..., 2] > -404); g = np.where(ok, r - R(th, np.clip(X[..., 2], -404, -60)), 1.0); out = np.full((n, 3), np.nan)
    for i in range(n):
        k = np.nonzero(g[i] < 0)[0]
        if not len(k) or k[0] == 0: continue
        a, b = tt[k[0] - 1], tt[k[0]]
        for _ in range(30):
            m = (a + b) / 2; x = o + D[i] * m; yc = float(YC(x[2])); v = np.hypot(x[0], x[1] - yc) - R(np.arctan2(abs(x[0]), x[1] - yc), x[2]); a, b = (m, b) if v > 0 else (a, m)
        out[i] = o + D[i] * (a + b) / 2
    return out
def calque(photo, courbes, cadre, sortie, taille=1700, gamma=1.0, ep=1):
    """courbes : [(X (n,3), couleur)] ; cadre = x0, y0, largeur, hauteur en pixels de la photo."""
    im = Image.open(os.path.join(ICI, "photos", photo + ".jpg")).convert("RGB"); x0, y0, w, h = cadre; im = im.crop((x0, y0, x0 + w, y0 + h)); k = taille / max(w, h); im = im.resize((int(w * k), int(h * k)), Image.LANCZOS)
    if gamma != 1: im = im.point([int(255 * (i / 255) ** (1 / gamma)) for i in range(256)] * 3)
    d = ImageDraw.Draw(im)
    for X, c in courbes:
        P = (proj(photo, X) - [x0, y0]) * k
        if len(P) == 1: d.ellipse([P[0, 0] - 4, P[0, 1] - 4, P[0, 0] + 4, P[0, 1] + 4], outline=c); continue
        P = [tuple(p) for p in P if np.isfinite(p).all()]; d.line(P, fill=c, width=ep)
    im.save(sortie, quality=90); print(sortie, im.size)
