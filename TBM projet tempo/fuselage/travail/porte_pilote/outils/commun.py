# -*- coding: utf-8 -*-
"""Aides d'etude (hors Blender) : projection dans les photos calees, dessin."""
import sys, json, os
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0, W + "/fuselage/src")
import numpy as np, cotes_fuselage as F, tolerie as T, surface_fuselage as S
PH = json.load(open(W + "/fuselage/src/photos_fus.json", encoding="utf8"))
T0 = W + "/fuselage/travail/porte_pilote/"


def proj(vue, P):
    """points H -> pixels de vues_fus/<vue>.jpg ; rend aussi la profondeur."""
    q = PH["vues"][vue]; c = PH["cameras"][q["photo"]]; P = np.atleast_2d(np.asarray(P, float)); X = (P - np.array(c["pos"])) @ np.array(c["R"]).T
    u = c["w"] / 2 + c["f"] * X[:, 0] / X[:, 2]; v = c["h"] / 2 + c["f"] * X[:, 1] / X[:, 2]; k = 1200 / q["w"]; return np.stack([(u - q["x0"]) * k, (v - q["y0"]) * k], 1)


def rayon(vue, uv):
    """pixels de vues_fus/<vue>.jpg -> origine et direction du rayon dans H."""
    q = PH["vues"][vue]; c = PH["cameras"][q["photo"]]; k = q["w"] / 1200; uv = np.atleast_2d(np.asarray(uv, float)); u = uv[:, 0] * k + q["x0"]; v = uv[:, 1] * k + q["y0"]
    d = np.stack([(u - c["w"] / 2) / c["f"], (v - c["h"] / 2) / c["f"], np.ones(len(u))], 1) @ np.array(c["R"]); return np.array(c["pos"], float), d / np.linalg.norm(d, axis=1, keepdims=True)


def projphoto(photo, P):
    c = PH["cameras"][photo]; P = np.atleast_2d(np.asarray(P, float)); X = (P - np.array(c["pos"])) @ np.array(c["R"]).T
    return np.stack([c["w"] / 2 + c["f"] * X[:, 0] / X[:, 2], c["h"] / 2 + c["f"] * X[:, 1] / X[:, 2]], 1)


ZOOM = {"ho": ("fhahf651", W + "/fuselage/recherche/photos/vues/hahf_pilote.png", 1400, 85, 950, 85, 4.2), "dh": ("n960dh", W + "/fuselage/recherche/photos/vues/n960dh_pilote.png", 1600, 65, 1100, 193, 3.2)}


def projz(z, P):
    ph, f, u0, x0, v0, y0, k = ZOOM[z]; q = projphoto(ph, P); return np.stack([x0 + (q[:, 0] - u0) * k, y0 + (q[:, 1] - v0) * k], 1)


def rayonz(z, xy):
    ph, f, u0, x0, v0, y0, k = ZOOM[z]; c = PH["cameras"][ph]; xy = np.atleast_2d(np.asarray(xy, float)); u = u0 + (xy[:, 0] - x0) / k; v = v0 + (xy[:, 1] - y0) / k
    d = np.stack([(u - c["w"] / 2) / c["f"], (v - c["h"] / 2) / c["f"], np.ones(len(u))], 1) @ np.array(c["R"]); return np.array(c["pos"], float), d / np.linalg.norm(d, axis=1, keepdims=True)
