# -*- coding: utf-8 -*-
"""Controle sans Blender de la nouvelle tranche de porte : compare le fichier commun et la copie corrigee (travail/neuf/pieces_capot.py)."""
import sys, os, importlib.util, math
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
for n in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "mathutils.kdtree"): sys.modules.setdefault(n, MagicMock())
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(T, "avion", "src"))
import numpy as np


def charge(f, nom):
    s = importlib.util.spec_from_file_location(nom, f); m = importlib.util.module_from_spec(s); sys.modules[nom] = m; s.loader.exec_module(m); return m


A = charge(os.path.join(T, "avion", "src", "pieces_capot.py"), "ancien"); B = charge(os.path.join(T, "barre_capot", "travail", "neuf", "pieces_capot.py"), "neuf")
tri = lambda p: sum(len(f) - 2 for f in p.f)
for c in (1, -1):
    a, b = A.dedans_porte(c), B.dedans_porte(c); Va, Vb = np.array(a.v), np.array(b.v); n = len(Va)
    print("cote", c, "triangles", tri(a), "->", tri(b), " sommets", n, "->", len(Vb), " ecart des sommets communs : moyen %.4f, maxi %.4f in" % (np.linalg.norm(Vb[:n] - Va, axis=1).mean(), np.linalg.norm(Vb[:n] - Va, axis=1).max()))
    for nom, z, F in (("devant", 1, None), ("derriere", -1, None)):
        g = [f for f in b.f if min(f) >= n]; g = [f for f in g if (np.cross(Vb[f[1]] - Vb[f[0]], Vb[f[2]] - Vb[f[0]])[2] > 0) == (z > 0)]; print("  ", nom, len(g), "faces", end=" ")
        if not g: print(); continue
        # contour exterieur : aretes d'une seule face dont les deux bouts sont dehors
        from collections import Counter
        C = Counter(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in g for i in range(len(f))); s = {i for f in g for i in f}; D = B.demi(50.0)
        k = sorted(s, key=lambda i: Vb[i][1]); uv = {}
        for f, u in zip(b.f, b.uv):
            for i, w in zip(f, u): uv[i] = w
        ext = sorted((i for i in s if abs((uv[i][0] - 900 - 40 * z)) < 1e-6), key=lambda i: uv[i][1]); P = Vb[ext][:, :2]; d = np.diff(P, axis=0); an = np.degrees(np.unwrap(np.arctan2(d[:, 1], d[:, 0]))); v = np.abs(np.diff(an))
        print("contour exterieur", len(ext), "points, angle entre deux cotes : maxi %.1f, median %.1f deg" % (v.max(), np.median(v)))
        q = np.array([A.pt(A.A_S - p[2], A.abscisse(A.A_S - p[2], y=p[1]) if p[1] < 9 else A.abscisse(A.A_S - p[2], x=abs(p[0])), c) for p in Vb[ext]]); print("    au dessus de la ligne brisee de la peau : maxi %.3f in" % np.linalg.norm((q - Vb[ext])[:, :2], axis=1).max())
