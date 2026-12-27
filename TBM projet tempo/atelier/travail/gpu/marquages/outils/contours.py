# -*- coding: utf-8 -*-
"""Contours a mi-encre d'une image (marching squares, precision inferieure au pixel) : gabarit de mesure du logo, pas une vectorisation."""
import numpy as np
from PIL import Image
SRC="H:/TBM 980/TBM 960/TBM projet tempo/gpu/archive/GPU-Raystudio/04_Details_4K/06_Logo_Raystudio.png"


def encre(im):
    """encre = canal le plus sombre (noir, rouge et gris contre blanc)"""
    return np.asarray(im.convert("RGB")).astype(float).min(2)


def contours(V, niveau):
    """lignes fermees de la frontiere V = niveau ; rend une liste de tableaux (n, 2) en pixels (centre du pixel = +0,5)."""
    H, W = V.shape; B = V < niveau
    seg = {}
    # aretes horizontales h(j,i) entre (i,j)-(i+1,j) et verticales v(j,i) entre (i,j)-(i,j+1)
    def ph(j, i): t = (niveau - V[j, i]) / (V[j, i + 1] - V[j, i]); return (i + t + .5, j + .5)
    def pv(j, i): t = (niveau - V[j, i]) / (V[j + 1, i] - V[j, i]); return (i + .5, j + t + .5)
    c = B[:-1, :-1] * 1 + B[:-1, 1:] * 2 + B[1:, 1:] * 4 + B[1:, :-1] * 8
    J, I = np.where((c > 0) & (c < 15)); suite = {}
    T = {1: [("L", "T")], 2: [("T", "R")], 3: [("L", "R")], 4: [("R", "B")], 5: [("L", "T"), ("R", "B")], 6: [("T", "B")], 7: [("L", "B")], 8: [("B", "L")], 9: [("B", "T")], 10: [("T", "R"), ("B", "L")], 11: [("B", "R")], 12: [("R", "L")], 13: [("R", "T")], 14: [("T", "L")]}
    pts = {}
    for j, i in zip(J.tolist(), I.tolist()):
        e = {"T": ("h", j, i), "B": ("h", j + 1, i), "L": ("v", j, i), "R": ("v", j, i + 1)}
        for a, b in T[int(c[j, i])]:
            suite[e[a]] = e[b]
    for k in set(suite) | set(suite.values()):
        pts[k] = ph(k[1], k[2]) if k[0] == "h" else pv(k[1], k[2])
    out = []; reste = dict(suite)
    while reste:
        k0 = next(iter(reste)); L = []; k = k0
        while k in reste: L.append(pts[k]); k = reste.pop(k)
        out.append(np.array(L))
    return out


def aire(P): x, y = P[:, 0], P[:, 1]; return .5 * float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())


if __name__ == "__main__":
    V = encre(Image.open(SRC)); C = contours(V, 128.0); C = [c for c in C if abs(aire(c)) > 300]
    for n, c in enumerate(sorted(C, key=lambda c: c[:, 0].min())): print(n, len(c), "aire %.0f" % aire(c), "x %.1f a %.1f" % (c[:, 0].min(), c[:, 0].max()), "y %.1f a %.1f" % (c[:, 1].min(), c[:, 1].max()))
