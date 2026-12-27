# -*- coding: utf-8 -*-
"""cam.py : cameras calees des photos (D de face, E oblique, A en vol, F depuis la cabine) appliquees au repere H, et dessin d'aretes sur la photo."""
import sys, json, numpy as np
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R
Image.MAX_IMAGE_PIXELS = None
C_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/cotes/"; W = json.load(open(C_ + "grand2.json")); CAMS = {k: np.array(W[k]) for k in "DEABF"}; FIC = dict(D="dash.jpg", E="eb656.jpg", A="ao7.jpg", F="eb653.jpg", B="ao8.jpg")
TH = -W["t"][0]; C, S = np.cos(TH), np.sin(TH); Y0, A0 = 13.5 + W["t"][4], -113.26 + W["t"][5]; S0 = np.diag([-1., -1., 1.])
def Pinv(X):
    X = np.atleast_2d(np.asarray(X, float)); y, a = X[:, 1] - Y0, X[:, 2] - A0; return np.stack([X[:, 0], 13.5 + C * y + S * a, -113.26 - S * y + C * a], 1)
def H(P):
    P = np.atleast_2d(np.asarray(P, float)); y, a = P[:, 1] - 13.5, P[:, 2] + 113.26; return np.stack([P[:, 0], Y0 + C * y - S * a, A0 + S * y + C * a], 1)
def proj(k, X, z=False):
    c = CAMS[k]; P = Pinv(X); M = R.from_rotvec(c[3:6]).as_matrix() @ S0; Q = (P - c[:3]) @ M.T; X_, Y = Q[:, 0] / Q[:, 2], Q[:, 1] / Q[:, 2]; r2 = X_ * X_ + Y * Y; g = 1 + c[9] * r2 + c[10] * r2 * r2; r = np.stack([c[7] + c[6] * X_ * g, c[8] + c[6] * Y * g], 1); return (r, Q[:, 2]) if z else r
def rayon(k, uv):
    """rayon dans H : origine, direction"""
    c = CAMS[k]; uv = np.atleast_2d(np.asarray(uv, float)); X = (uv[:, 0] - c[7]) / c[6]; Y = (uv[:, 1] - c[8]) / c[6]; x, y = X.copy(), Y.copy()
    for _ in range(25): r2 = x * x + y * y; g = 1 + c[9] * r2 + c[10] * r2 * r2; x, y = X / g, Y / g
    M = R.from_rotvec(c[3:6]).as_matrix() @ S0; d = np.stack([x, y, np.ones(len(x))], 1) @ M; o = c[:3]; a, b = H(o[None])[0], H(o[None] + d); e = b - a; return a, e / np.linalg.norm(e, axis=1)[:, None]
_im = {}
def photo(k, larg=None):
    if k not in _im: _im[k] = Image.open(C_ + FIC[k]).convert("RGB")
    im = _im[k]; return im if larg is None else im.resize((larg, round(im.size[1] * larg / im.size[0])), Image.LANCZOS)
def trace(k, lignes, larg=1600, fichier="o.png", cadre=None, ep=1):
    """lignes : liste (points H (n,3), couleur). cadre : (x0, y0, x1, y1) en pixels de la photo entiere."""
    im = photo(k); w = im.size[0]; x0, y0, x1, y1 = cadre or (0, 0, w, im.size[1]); e = larg / (x1 - x0); im = im.crop((int(x0), int(y0), int(x1), int(y1))).resize((larg, round((y1 - y0) * e)), Image.LANCZOS); d = ImageDraw.Draw(im)
    for P, c in lignes:
        q, z = proj(k, P, True); q = (q - (x0, y0)) * e; ok = (z > 2) & (np.abs(q) < 20000).all(1)
        for i in range(len(q) - 1):
            if ok[i] and ok[i + 1]: d.line([tuple(q[i]), tuple(q[i + 1])], fill=c, width=ep)
    im.save(fichier); return im
def aretes(v, t, angle=25):
    """aretes vives et bords d'un maillage : liste de segments"""
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; _, k = np.unique(np.round(v, 3), axis=0, return_inverse=True); k = k.ravel(); E = {}
    for i, f in enumerate(k[t]):
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault((min(f[a], f[b]), max(f[a], f[b])), []).append((i, t[i][a], t[i][b]))
    o = []
    for l in E.values():
        if len(l) == 1 or (len(l) == 2 and n[l[0][0]] @ n[l[1][0]] < np.cos(np.radians(angle))): o.append(v[[l[0][1], l[0][2]]])
    return o
if __name__ == "__main__":
    print({k: H(CAMS[k][:3][None])[0].round(2).tolist() for k in CAMS})
    from coupe import charge
    E = charge(); G = []
    for n, c in (("VITRE_PILOTE", "red"), ("VITRE_DROITE", "red"), ("VITRE_PB_G", "red"), ("VITRE_PB_D", "red"), ("PP_GARNITURE_HAUT", "orange"), ("PP_GARNITURE_BAS", "orange"), ("PP_ACCOUDOIR", "yellow"), ("CABINE_ACCOUDOIR_DROIT", "yellow"), ("CABINE_CASQUETTE", "cyan"), ("CABINE_PLAFOND", "lime"), ("CABINE_COFFRET_PLAFOND", "lime"), ("CABINE_PARE_SOLEIL_BRAS", "magenta"), ("CABINE_PARE_SOLEIL", "magenta"), ("VITRE_PB_MONTANT_INT", "blue"), ("VITRE_DROITE_CADRE_INT", "blue"), ("VITRE_PB_CADRE_INT", "blue"), ("CABINE_PAROIS_POSTE", "green"), ("CABINE_EXTINCTEUR", "red"), ("CABINE_GARNI_HAUT_D", "white"), ("CABINE_GARNI_HAUT_G", "white")):
        G += [(s, c) for s in aretes(*E[n])]
    trace("D", G, 1900, "images/sup_D_actuel.png")
