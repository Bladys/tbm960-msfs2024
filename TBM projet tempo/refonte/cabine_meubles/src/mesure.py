# -*- coding: utf-8 -*-
"""Points lus sur les photos calees de cabine (F-HAHF 652, N960MR M3 et M4, guide p. 11) -> repere H, sur la paroi du modele d'avant la refonte."""
import sys, json
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
from parois import maille, coupe
C652 = np.array(json.load(open(K.W + "cabine_cam.json"))["EB237652"]); MR = json.load(open(K.W + "mr_cam.json")); G11 = np.array(json.load(open(K.W + "g11_cam.json")))
# decoupes de images/ref : (camera, x0, y0, zoom, echelle photo -> camera)
DEC = dict(fhahf_droite_av=(C652, 830, 740, 2.6, 6720 / 2400), fhahf_droite_ar=(C652, 1100, 740, 2.2, 6720 / 2400), mr_table=(np.array(MR["M3"]), 330, 180, 2.8, 1.0), mr_face=(np.array(MR["M4"]), 120, 200, 1.9, 1.0), atacama_droite=(G11, 150, 420, 3.0, 1.0), atacama_gauche=(G11, 940, 420, 2.8, 1.0), london_droite=(G11, 150, 460, 2.5, 1.0), london_gauche=(G11, 940, 460, 2.8, 1.0))
_M = {}


def m(nom):
    if nom not in _M: _M[nom] = maille(nom)
    return _M[nom]


def pixel(dec, uv): c, x0, y0, z, k = DEC[dec]; return np.array([(uv[0] / z + x0) * k, (uv[1] / z + y0) * k])


def sur(dec, uv, nom="CABINE_MUR_BAS_D"):
    """point de la paroi vu au pixel uv de la decoupe"""
    c = DEC[dec][0]; q = coupe(c, pixel(dec, uv), m(nom)); return None if q is None else np.array(q)


def plan(dec, uv, axe, val):
    """point du plan x, y ou a = val vu au pixel uv"""
    c = DEC[dec][0]; d = K.rayon(c, pixel(dec, uv))[0]; o = c[:3]; i = "xya".index(axe); return o + d * (val - o[i]) / d[i]


def vers(dec, P):
    """projette des points H dans la decoupe"""
    c, x0, y0, z, k = DEC[dec]; uv = K.proj(c, np.atleast_2d(P))[0]; return (uv / k - [x0, y0]) * z
