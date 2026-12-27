# -*- coding: utf-8 -*-
"""Graduations de station posees sur un bras dans les images du vrai avion : pour lire la place des rubans et des liens. python stations.py"""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import projette as p, numpy as np
from PIL import Image, ImageDraw
def graduations(n, a, b, r, s0, s1, cadre, sortie, z=2.0, pas=.5):
    im = Image.open(p.VD + "/v%s.png" % n).convert("RGB").crop(cadre); im = im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS); d = ImageDraw.Draw(im); a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a)
    C = p.camera(n) if hasattr(p, "camera") else None
    for s in np.arange(s0, s1 + 1e-6, pas):
        k = (s - a[2]) / (b[2] - a[2]); q = a + (b - a) * k; x = np.cross(t, (0, 1, 0)); x /= np.linalg.norm(x); y = np.cross(t, x); A = np.linspace(0, 2 * math.pi, 48); P = q + r * (np.cos(A)[:, None] * x + np.sin(A)[:, None] * y)
        # moitie visible : tournee vers la camera
        u, zc = p.projette(n, P); cam = np.array(p.Q["cameras"][p.Q["vues"][n]["cam"]]["C"]); cam = np.array([cam[0], cam[1], (-cam[2] - 3.85 - 31.53) * .967 + 31.6]); vis = ((P - q) @ (cam - q)) > r * r * .9; u = (u - np.array(cadre[:2])) * z; gros = abs(s - round(s)) < 1e-6
        for i in range(len(P) - 1):
            if vis[i] and vis[i + 1]: d.line([tuple(u[i]), tuple(u[i + 1])], fill=(255, 0, 255) if gros else (0, 220, 0), width=2 if gros else 1)
        if gros and vis.any(): i = int(np.argmin(np.where(vis, u[:, 1], 1e9))); d.text(tuple(u[i] + [-6, -14]), "%d" % s, fill=(255, 0, 255))
    im.save(sortie, quality=92); print(sortie, im.size)
if __name__ == "__main__":
    D = p.T + "/refonte/barre_capot/images/ref/" if hasattr(p, "T") else "H:/TBM 980/TBM 960/TBM projet tempo/refonte/barre_capot/images/ref/"; H = ((11.42, 6.86, 35.25), (20.01, 10.30, 68.4))
    graduations("865d", *H, .64, 48, 67, (0, 400, 700, 720), D + "sta_865_a.jpg"); graduations("865d", *H, .64, 57, 67, (650, 400, 1350, 760), D + "sta_865_b.jpg")
    graduations("877", *H, .64, 40, 67, (0, 0, 1900, 800), D + "sta_877.jpg", .75); graduations("874", *H, .64, 38, 67, (0, 60, 1900, 900), D + "sta_874.jpg", .75)
