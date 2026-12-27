# -*- coding: utf-8 -*-
"""Lecture de la photo de face du TBM 960 (AOPA) : toutes les vues disponibles ramenees dans les pixels de la photo d'origine, et passage pixel <-> repere de la jambe."""
import sys, json, os, math
import numpy as np
from PIL import Image
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; TR = W + "/train"; sys.path.insert(0, TR + "/src"); sys.dont_write_bytecode = True
import cotes_train as K
CAM = json.load(open(TR + "/cameras.json")); VUES = json.load(open(TR + "/vues.json"))
_c = CAM["aopa"]; R, t, f, C = np.array(_c["R"]), np.array(_c["t"]), _c["f"], np.array(_c["c"])
J = K.etat(1.0, _c["compression"], _c["braquage"], 0.0)["JAMBE"]            # identite : la jambe ne bouge pas
TH = J @ K.T2H                                                                # T -> H
INCL = math.radians(K.PHARE_INCL); ZL = np.array([0, -math.sin(INCL), math.cos(INCL)]); XL = np.array([1.0, 0, 0]); YL = np.cross(ZL, XL); O = np.array(K.PHARE_T)


def px(P):
    """Points du repere T -> pixels de la photo d'origine."""
    P = np.atleast_2d(np.asarray(P, float)); h = P @ TH[:3, :3].T + TH[:3, 3]; c = h @ R.T + t; return np.stack([C[0] + f * c[:, 0] / c[:, 2], C[1] + f * c[:, 1] / c[:, 2]], 1)


def rayon(q):
    """Pixels d'origine -> origine et direction du rayon dans T."""
    q = np.atleast_2d(np.asarray(q, float)); d = np.stack([(q[:, 0] - C[0]) / f, (q[:, 1] - C[1]) / f, np.ones(len(q))], 1) @ R; o = -R.T @ t; I = np.linalg.inv(TH); return I[:3, :3] @ o + I[:3, 3], d @ I[:3, :3].T


def sur_plan(q, p, n):
    """Pixels d'origine -> points de T dans le plan (p, n)."""
    o, d = rayon(q); p, n = np.asarray(p, float), np.asarray(n, float); s = ((p - o) @ n) / (d @ n); return o + d * s[:, None]


def dans_glace(q, z=0.0):
    """Pixels -> (u, v) dans le plan de la glace, decale de z suivant la normale. u vers la gauche de l'avion, v vers le haut."""
    P = sur_plan(q, O + z * ZL, ZL) - O; return np.stack([P @ XL, P @ YL], 1)


def de_glace(uv, z=0.0):
    uv = np.atleast_2d(np.asarray(uv, float)); z = np.broadcast_to(np.asarray(z, float), len(uv)); return O + uv[:, :1] * XL + uv[:, 1:2] * YL + z[:, None] * ZL


def charge(nom):
    """Rend (image float RGB, x0, y0, echelle) : pixel d'origine = x0 + e * colonne."""
    v = VUES[nom]; im = Image.open(TR + "/" + v["fichier"]).convert("RGB"); return np.asarray(im, float), v["x0"], v["y0"], v["w"] / im.width


def lit(im, x, y):
    """Echantillonnage bicubique approche (bilineaire suffit) d'une image float."""
    from scipy.ndimage import map_coordinates
    return np.stack([map_coordinates(im[..., i], [y, x], order=3, mode="constant", cval=0) for i in range(im.shape[2])], -1)
