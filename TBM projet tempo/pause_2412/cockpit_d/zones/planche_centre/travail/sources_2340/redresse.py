# -*- coding: utf-8 -*-
"""Photos redressees sur les plans de la planche, a l'echelle (lecture seule des calages de T/cockpit/recherche/cotes).
redresse(photo, plan, x0, x1, s0, s1, px_par_mm, h) : x en pouces dans H (gauche > 0), s en mm le long de la tole depuis le point du plan, h en mm au-dessus. L'image rendue se lit comme le pilote voit : gauche de l'avion a gauche."""
import json, numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import map_coordinates
T = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/"; C = T + "cotes/"; I = T + "photos/images/"
Image.MAX_IMAGE_PIXELS = None
w = json.load(open(C + "grand2.json")); pm = json.load(open(C + "postmod_cam.json"))
CAM = {k: np.array(w[k]) for k in "DEABF"}; CAM.update({k: np.array(pm[k]) for k in "VPNQ"})
IMG = dict(D=C + "dash.jpg", E=C + "eb656.jpg", A=C + "ao7.jpg", N=I + "04a_bandeau_haut_en_vol.png", V=I + "03a_tableau_gauche_entier.png", Q=I + "05a_tableau_droit_en_vol.png", B=C + "ao6.jpg")
TH = -w["t"][0]; c_, s_ = np.cos(TH), np.sin(TH); Y0, A0 = 13.5 + w["t"][4], -113.26 + w["t"][5]; S0 = np.diag([-1., -1., 1.])
def H2P(X):
    X = np.atleast_2d(np.asarray(X, float)); y, a = X[:, 1] - Y0, X[:, 2] - A0; return np.stack([X[:, 0], 13.5 + c_ * y + s_ * a, -113.26 - s_ * y + c_ * a], 1)
def P2H(P):
    P = np.atleast_2d(np.asarray(P, float)); y, a = P[:, 1] - 13.5, P[:, 2] + 113.26; return np.stack([P[:, 0], Y0 + c_ * y - s_ * a, A0 + s_ * y + c_ * a], 1)
def proj(c, P):
    M = R.from_rotvec(c[3:6]).as_matrix() @ S0; Q = (P - c[:3]) @ M.T; X, Y = Q[:, 0] / Q[:, 2], Q[:, 1] / Q[:, 2]; r2 = X * X + Y * Y; g = 1 + c[9] * r2 + c[10] * r2 * r2; return np.stack([c[7] + c[6] * X * g, c[8] + c[6] * Y * g], 1)
PLANS = dict(ecran=((13.53, -113.18), .1078), bandeau=((19.15, -113.99), .1078), colonne=((13.52, -113.12), .1078), bas=((6.83, -114.58), .4537))
def pt(plan, x, s, h=0.):
    """x en pouces, s et h en mm -> H en pouces"""
    (y0, a0), p = PLANS[plan]; t = np.arctan(p); x, s, h = np.broadcast_arrays(np.asarray(x, float), np.asarray(s, float) / 25.4, np.asarray(h, float) / 25.4)
    return np.stack([x, y0 + s * np.cos(t) + h * np.sin(t), a0 + s * np.sin(t) - h * np.cos(t)], -1)
_c = {}
def photo(k):
    if k not in _c: _c[k] = np.asarray(Image.open(IMG[k]).convert("RGB"), np.float32)
    return _c[k]
def redresse(k, plan, x0, x1, s0, s1, e=4., h=0., sortie=None, gain=1., gamma=1.):
    """x0 > x1 : x0 a gauche de l'image"""
    n, m = int(round((x0 - x1) * 25.4 * e)), int(round((s1 - s0) * e)); u = x0 - (np.arange(n) + .5) / e / 25.4; v = s1 - (np.arange(m) + .5) / e; U, V_ = np.meshgrid(u, v); X = pt(plan, U.ravel(), V_.ravel(), h); q = proj(CAM[k], H2P(X)); A = photo(k)
    o = np.stack([map_coordinates(A[..., i], [q[:, 1], q[:, 0]], order=1, mode="constant") for i in range(3)], -1).reshape(m, n, 3)
    if gain != 1 or gamma != 1: o = 255 * np.clip(o / 255 * gain, 0, 1) ** gamma
    im = Image.fromarray(o.clip(0, 255).astype(np.uint8))
    if sortie: im.save(sortie, quality=92)
    return im
