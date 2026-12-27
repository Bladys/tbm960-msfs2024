# Outils communs : mes sources chargees sans Blender, cameras du relecteur (photos calees et images video 1171-1174 s).
import sys, os, json, math
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.kdtree", "mathutils.geometry"): sys.modules.setdefault(m, MagicMock())
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import least_squares
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
MOI = W + "/nez3/capot_dehors"; RL = W + "/relecture_nez/capot"
sys.path.insert(0, os.environ.get("SRC", MOI + "/src"))
import pieces_capot as PC, cotes_moteur as K, formes as FO
TAILLE = dict(usine=(4000, 2664), fhahf554=(3840, 2560), n330kt=(6000, 4000), n961pg=(6000, 4000), oeemh=(3800, 2534), n4md=(6000, 4000), fhahf651=(3840, 2560), n960dh=(3840, 2560), fhahf22=(6000, 4000), juco=(3500, 2333), wab3=(6720, 4480))
Z_ = np.load(W + "/fuselage/pointage/faisceau.npz", allow_pickle=True); CAM = {str(k): Z_["C"][i] for i, k in enumerate(Z_["photos"])}
if os.path.exists(W + "/fuselage/pointage/cameras_plus.json"): CAM.update({k: np.array(v) for k, v in json.load(open(W + "/fuselage/pointage/cameras_plus.json")).items()})
CAM["n961pg"] = np.array(json.load(open(RL + "/pg_cam.json"))); CAM["juco"] = np.array(json.load(open(RL + "/juco_cam.json"))); CAM["wab3"] = np.array(json.load(open(RL + "/wab3_cam.json")))
FICH = {k: W + "/fuselage/pointage/photos/%s.jpg" % k for k in TAILLE}; FICH.update(juco=W + "/train/travail/capot/ph/09juco.webp", wab3=W + "/train/travail/capot/ph/98wab3.jpg")
B = {"n330kt": (1180, 2110, 5.0), "n960dh": (738, 1245, 11.0), "juco": (1440, 1010, 5.0), "wab3": (4120, 1960, 1.9)}      # origine et echelle des agrandissements du relecteur


def proj(photo, X):
    q = CAM[photo]; w = TAILLE[photo]; X = np.asarray(X, float).reshape(-1, 3); f = np.exp(q[0]) * 1000; Xc = Ro.from_rotvec(q[1:4]).as_matrix() @ (X - q[4:7]).T; u = Xc[:2] / Xc[2]; r2 = (u ** 2).sum(0); u = u * (1 + q[7] * r2)
    return np.stack([w[0] / 2 + f * u[0], w[1] / 2 + f * u[1], Xc[2]], 1)


def ech(photo, X):
    X = np.array(X, float); a = proj(photo, X[None])[0, :2]; return max(float(np.linalg.norm(proj(photo, (X + e)[None])[0, :2] - a)) for e in np.eye(3))


KK = .3052083; D_ = json.load(open(RL + "/recale.json")); NV = D_["N"]; PV = np.array(D_["p"]["f fixe 2948"])


def camv(n):
    i = NV.index(n); return PV[1 + 7 * i:7 + 7 * i], PV[0] * 1000, PV[7 + 7 * i]


def projv(n, X):
    q, f, k = camv(n); X = np.atleast_2d(X); R = Ro.from_rotvec(q[:3]).as_matrix(); Q = (X - q[3:6]) @ R.T; z = np.minimum(Q[:, 2], -1e-3); u = np.c_[1920 + -f * Q[:, 0] / z, 1080 + f * Q[:, 1] / z] * KK; u[:, 0] += k * (u[:, 1] - 330); return u


def echv(n, X):
    X = np.array(X, float); a = projv(n, X[None])[0]; return max(float(np.linalg.norm(projv(n, (X + e)[None])[0] - a)) for e in np.eye(3))


def crop(photo, box, larg, gamma=1.0):
    im = Image.open(FICH[photo]).convert("RGB"); x, y, w, h = box; im = im.crop((int(x), int(y), int(x + w), int(y + h))); k = larg / w; im = im.resize((int(larg), int(round(h * k))), Image.LANCZOS)
    return im.point([int(255 * (i / 255) ** (1 / gamma)) for i in range(256)] * 3) if gamma != 1 else im


def sur(s, y, c=1, d=0.0):
    return np.asarray(PC.pt(s, PC.abscisse(s, y=y), c, d), float).ravel()


def dpoly(P, Q, ferme=True):
    """Distance de chaque point de P a la ligne Q."""
    a = Q if ferme else Q[:-1]; b = np.roll(Q, -1, 0) if ferme else Q[1:]; ab = b - a; D = P[:, None] - a[None]; t = np.clip((D * ab).sum(2) / ((ab ** 2).sum(1) + 1e-9), 0, 1); return np.hypot(*np.moveaxis(D - ab * t[..., None], 2, 0)).min(1)


def dedans(P, Q):
    a = Q; b = np.roll(Q, -1, 0); ab = b - a; cr = (a[None, :, 1] > P[:, 1:2]) != (b[None, :, 1] > P[:, 1:2]); xi = a[None, :, 0] + (P[:, 1:2] - a[None, :, 1]) * ab[None, :, 0] / np.where(np.abs(ab[None, :, 1]) < 1e-9, 1e-9, ab[None, :, 1]); return ((P[:, 0:1] < xi) & cr).sum(1) % 2 == 1


def sdpoly(P, Q):
    d = dpoly(P, Q); return np.where(dedans(P, Q), -d, d)
