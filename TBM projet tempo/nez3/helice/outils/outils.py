# -*- coding: utf-8 -*-
"""Photos calees -> meme point de vue que le visionneur."""
import json, os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial.transform import Rotation as Rot
Image.MAX_IMAGE_PIXELS = None
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; D = W + "/relecture_nez/helice"
TAILLE = dict(usine=(4000, 2664), fhahf554=(3840, 2560), n330kt=(6000, 4000), n961pg=(6000, 4000), oeemh=(3800, 2534), n4md=(6000, 4000), fhahf651=(3840, 2560), n960dh=(3840, 2560), fhahf22=(6000, 4000))
CAM = {}
z = np.load(W + "/fuselage/pointage/faisceau.npz", allow_pickle=True)
for i, p in enumerate(z["photos"]): CAM[str(p)] = z["C"][i]
for k, v in json.load(open(W + "/fuselage/pointage/cameras_plus.json")).items(): CAM[k] = np.array(v)
F = os.path.join(D, "cams_helice.json")
if os.path.exists(F):
    for k, v in json.load(open(F)).items(): CAM[k] = np.array(v)
def cam(p):
    q = CAM[p]; return dict(f=float(np.exp(q[0]) * 1000), R=Rot.from_rotvec(q[1:4]).as_matrix(), pos=np.array(q[4:7], float), k1=float(q[7]), w=TAILLE[p][0], h=TAILLE[p][1])
def proj(C, X):
    X = np.atleast_2d(np.asarray(X, float)); Xc = (X - C["pos"]) @ C["R"].T; u = Xc[:, 0] / Xc[:, 2]; v = Xc[:, 1] / Xc[:, 2]; k = 1 + C["k1"] * (u * u + v * v)
    return np.stack([C["w"] / 2 + C["f"] * u * k, C["h"] / 2 + C["f"] * v * k], 1)
CH = np.radians(24)
def vcam(az, el, r, c, W_, H_):
    """camera du visionneur : renvoie pos, base (x droite, y haut, z arriere), focale en px"""
    a, e = np.radians([az, el]); h = np.tan(CH / 2); ra = W_ / H_; d = r / np.sin(np.arctan(h * min(1, ra))); z = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); o = np.array(c, float) + d * z
    x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); return dict(o=o, B=np.array([x, y, z]), f=H_ / 2 / h, W=W_, H=H_, d=d)
def vproj(V, X):
    X = np.atleast_2d(np.asarray(X, float)); q = (X - V["o"]) @ V["B"].T; return np.stack([V["W"] / 2 + V["f"] * q[:, 0] / -q[:, 2], V["H"] / 2 - V["f"] * q[:, 1] / -q[:, 2]], 1)
def reglage(pos, c, W_, H_):
    """az, el, r du visionneur pour que sa camera soit en pos et vise c"""
    v = np.array(pos, float) - np.array(c, float); d = np.linalg.norm(v); z = v / d; el = np.degrees(np.arcsin(z[1])); az = np.degrees(np.arctan2(z[0], z[2])); h = np.tan(CH / 2); return float(az), float(el), float(d * np.sin(np.arctan(h * min(1, W_ / H_)))), d
_IM = {}
def photo(p):
    if p not in _IM: _IM[p] = np.asarray(Image.open(W + "/fuselage/pointage/photos/%s.jpg" % p).convert("RGB")).astype(np.float32)
    return _IM[p]
def redresse(p, V, boite=None, ech=1.0, C=None):
    """photo p vue par la camera V du visionneur (meme centre optique suppose) ; boite = (x0,y0,x1,y1) en px du visionneur, ech = agrandissement"""
    C = C or cam(p); x0, y0, x1, y1 = boite or (0, 0, V["W"], V["H"]); n, m = int((x1 - x0) * ech), int((y1 - y0) * ech)
    X, Y = np.meshgrid(x0 + (np.arange(n) + .5) / ech, y0 + (np.arange(m) + .5) / ech); q = np.stack([(X - V["W"] / 2) / V["f"], -(Y - V["H"] / 2) / V["f"], -np.ones_like(X)], -1); d = q @ V["B"]; c = d @ C["R"].T
    u, v = c[..., 0] / c[..., 2], c[..., 1] / c[..., 2]; k = 1 + C["k1"] * (u * u + v * v); im = photo(p); ex, ey = im.shape[1] / C["w"], im.shape[0] / C["h"]; px = (C["w"] / 2 + C["f"] * u * k) * ex - .5; py = (C["h"] / 2 + C["f"] * v * k) * ey - .5
    return Image.fromarray(np.stack([map_coordinates(im[..., i], [py, px], order=1, cval=128) for i in range(3)], -1).clip(0, 255).astype(np.uint8))
