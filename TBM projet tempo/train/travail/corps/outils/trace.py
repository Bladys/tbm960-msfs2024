# -*- coding: utf-8 -*-
"""Trace des points et des cercles du repere T sur une vue calee de l'avion. Importer : Vue(nom).trace([...])"""
import sys, json, os, numpy as np
from PIL import Image, ImageDraw
TR = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train"; sys.path.insert(0, TR + "/src"); sys.dont_write_bytecode = True
import cotes_train as K
class Vue:
    def __init__(s, nom, e=2.0):
        s.nom = nom; v = json.load(open(TR + "/vues.json"))[nom]; c = json.load(open(TR + "/cameras.json"))[v["photo"]]; s.v, s.c = v, c; s.im = Image.open(TR + "/" + v["fichier"]).convert("RGB"); s.k = s.im.width / v["w"]; s.e = e; s.im = s.im.resize((int(s.im.width * e), int(s.im.height * e)), Image.LANCZOS); s.d = ImageDraw.Draw(s.im); s.R, s.t = np.array(c["R"], float), np.array(c["t"], float)
    def px(s, P):
        P = np.atleast_2d(P).astype(float); H = P @ K.T2H[:3, :3].T + K.T2H[:3, 3]; q = H @ s.R.T + s.t; return np.stack([(s.c["f"] * q[:, 0] / q[:, 2] + s.c["c"][0] - s.v["x0"]) * s.k * s.e, (s.c["f"] * q[:, 1] / q[:, 2] + s.c["c"][1] - s.v["y0"]) * s.k * s.e], 1)
    def ligne(s, P, coul=(0, 255, 60), w=2, txt=None):
        q = [tuple(a) for a in s.px(P)]; s.d.line(q, fill=coul, width=w)
        if txt: s.d.text(q[len(q) // 2], txt, fill=coul)
    def cercle(s, y, r, coul=(0, 255, 60), a0=0, a1=360, txt=None):
        t = np.radians(np.linspace(a0, a1, 121)); s.ligne(np.stack([r * np.sin(t), np.full(121, y), r * np.cos(t)], 1), coul, 2, txt)
    def cercle_x(s, x, y, z, r, coul=(0, 255, 60)):
        t = np.radians(np.linspace(0, 360, 91)); s.ligne(np.stack([np.full(91, x), y + r * np.cos(t), z + r * np.sin(t)], 1), coul)
    def sauve(s, f, b=None):
        im = s.im if b is None else s.im.crop([int(q * s.e) for q in b]); im.save(f, quality=92); print(f, im.size)
class Photo(Vue):
    """Vue calee avec retour des pixels vers l'espace (pixels de la vue, sans agrandissement)."""
    def __init__(s, nom): super().__init__(nom, 1.0); s.Ri = s.R.T
    def rayon(s, u, v):
        X = np.array([(u / s.k + s.v["x0"] - s.c["c"][0]) / s.c["f"], (v / s.k + s.v["y0"] - s.c["c"][1]) / s.c["f"], 1.0]); C = -s.Ri @ s.t; d = s.Ri @ X; Rt = K.T2H[:3, :3].T; return Rt @ (C - K.T2H[:3, 3]), Rt @ (d / np.linalg.norm(d))
    def sur(s, u, v, axe, val):
        C, d = s.rayon(u, v); i = "XYZ".index(axe); return C + d * (val - C[i]) / d[i]
