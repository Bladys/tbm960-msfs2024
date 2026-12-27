# -*- coding: utf-8 -*-
"""Coupes du poste : segments de l'intersection des triangles avec un plan. Pouces, repere H."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from gltf_np import Modele
ICI = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(ICI, "..", "images"); D = os.path.join(ICI, "..", "..", "avion", "projet", "model")

def charge(q=0, dossier=D, module="FUSELAGE", temps=None):
    m = Modele(os.path.join(dossier, "TBM960_%s_LOD%d.gltf" % (module, q))); R = []
    for n, cle, mat, X, I in m.morceaux(temps or {}): R.append((n, m.j["materials"][m.j["meshes"][m.N[cle[0]]["mesh"]]["primitives"][cle[1]]["material"]]["name"], X / .0254, I))
    return R

def coupe(T, axe, c):
    """T (n,3,3) ; segments (k,2,3) du plan coordonnee axe = c."""
    d = T[:, :, axe] - c; m = (d.min(1) < 0) & (d.max(1) >= 0); T, d = T[m], d[m]; S = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        q = (d[:, i] < 0) != (d[:, j] < 0); t = np.where(q, d[:, i] / np.where(q, d[:, i] - d[:, j], 1), 0)[:, None]; S.append((q, T[:, i] + t * (T[:, j] - T[:, i])))
    s = np.zeros((len(T), 2, 3)); k = np.zeros(len(T), int)
    for q, p in S:
        for z in (0, 1):
            w = q & (k == z); s[w, z] = p[w]
        k += q
    return s[k >= 2], np.flatnonzero(m)[k >= 2]

def dessine(R, axe, c, fen, ech, fichier, legende=True, extra=None):
    """fen = (u0, u1, v0, v1) dans le plan (a,y) si axe=0, (x,y) si axe=2, (x,a) si axe=1."""
    iu, iv = {0: (2, 1), 2: (0, 1), 1: (0, 2)}[axe]; u0, u1, v0, v1 = fen; W, H = int((u1 - u0) * ech), int((v1 - v0) * ech); im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im); pal = {}
    for u in np.arange(np.ceil(u0), u1): d.line([((u - u0) * ech, 0), ((u - u0) * ech, H)], fill=(235, 235, 235) if u % 5 else (200, 200, 210)); 
    for v in np.arange(np.ceil(v0), v1): d.line([(0, (v1 - v) * ech), (W, (v1 - v) * ech)], fill=(235, 235, 235) if v % 5 else (200, 200, 210))
    for u in np.arange(np.ceil(u0 / 5) * 5, u1, 5): d.text(((u - u0) * ech + 2, 2), "%g" % u, fill="blue")
    for v in np.arange(np.ceil(v0 / 5) * 5, v1, 5): d.text((2, (v1 - v) * ech - 12), "%g" % v, fill="blue")
    C = ["black", "red", "green", "blue", "orange", "purple", "brown", "teal", "magenta", "olive", "gray", "navy"]
    for n, mat, X, I in R:
        s, _ = coupe(X[I].astype(float), axe, c)
        if not len(s): continue
        q = (s[:, :, iu].max(1) > u0) & (s[:, :, iu].min(1) < u1) & (s[:, :, iv].max(1) > v0) & (s[:, :, iv].min(1) < v1)
        if not q.any(): continue
        col = pal.setdefault((n, mat), C[len(pal) % len(C)])
        for p in s[q]: d.line([((p[0, iu] - u0) * ech, (v1 - p[0, iv]) * ech), ((p[1, iu] - u0) * ech, (v1 - p[1, iv]) * ech)], fill=col, width=2)
    if legende:
        for i, (k, col) in enumerate(pal.items()): d.text((W - 330, 6 + 13 * i), "%s / %s" % k, fill=col)
    im.save(os.path.join(IMG, fichier)); return pal
if __name__ == "__main__":
    R = charge(0)
    dessine(R, 0, 6.0, (-138, -112, 20, 36), 55, "coupe_x6_haut.png"); dessine(R, 0, 13.0, (-138, -112, 20, 36), 55, "coupe_x13_haut.png")
