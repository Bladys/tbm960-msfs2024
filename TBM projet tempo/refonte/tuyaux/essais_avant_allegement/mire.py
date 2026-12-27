# -*- coding: utf-8 -*-
"""Projection exacte du modele (x gauche, y haut, s recul, pouces) dans les images calees de la video, et trace de sections par-dessus la photo.  Memes formules que regarde.py video=."""
import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
VD = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils/video_moteur/"; Q = json.load(open(VD + "cameras.json", encoding="utf8")); ST = .967


def camera(n):
    v = Q["vues"][n]; c = Q["cameras"][v["cam"]]; return v, c, np.array(c["R"]), np.array(c["C"], float)


def pix(n, P):
    """points (x, y, s) -> pixels de l'image v<n>.png, et distance."""
    v, c, R, C = camera(n); P = np.atleast_2d(np.asarray(P, float)); W = np.stack([P[:, 0], P[:, 1], -(3.85 + (P[:, 2] - 31.6) / ST + 31.53)], 1); q = (W - C) @ R.T; u, w = q[:, 0] / q[:, 2], q[:, 1] / q[:, 2]
    r2 = u * u + w * w; k = 1 + c["k1"] * r2                                  # inverse de a*(1 - k1 r2)
    for _ in range(4): ru, rw = u * k, w * k; k = 1 / (1 - c["k1"] * (ru * ru + rw * rw))
    X, Y = u * k * c["f"] + c["cx"], w * k * c["f"] + c["cy"]; return np.stack([(X - v["x0"]) * v["k"], (Y - v["y0"]) * v["k"]], 1), q[:, 2]


def rayon(n, px):
    """pixel -> origine et direction du rayon dans le repere (x, y, s) du modele."""
    v, c, R, C = camera(n); X, Y = px[0] / v["k"] + v["x0"], px[1] / v["k"] + v["y0"]; a, b = (X - c["cx"]) / c["f"], (Y - c["cy"]) / c["f"]; q = 1 - c["k1"] * (a * a + b * b); d = np.array([a * q, b * q, 1.0]) @ R
    f = lambda W: np.array([W[0], W[1], (-W[2] - 3.85 - 31.53) * ST + 31.6]); o = f(C); e = f(C + d) - o; return o, e / np.linalg.norm(e)


def oeil(n):
    c = camera(n)[3]; return np.array([c[0], c[1], (-c[2] - 3.85 - 31.53) * ST + 31.6])


def sur_plan(n, px, p, nor):
    o, d = rayon(n, px); nor = np.asarray(nor, float); return o + d * ((np.asarray(p, float) - o) @ nor) / (d @ nor)


def sur_droite(n, px, p, axe):
    """point de la droite (p, axe) le plus proche du rayon ; rend (abscisse, ecart)."""
    o, d = rayon(n, px); p, axe = np.asarray(p, float), np.asarray(axe, float); axe = axe / np.linalg.norm(axe); w = p - o; b = d @ axe; dd, e = d @ w, axe @ w; t = (b * dd - e) / (1 - b * b); m = p + axe * t; u = (m - o) @ d; return t, np.linalg.norm(m - o - d * u)


def cercle(c, axe, r, n=48):
    axe = np.asarray(axe, float) / np.linalg.norm(axe); h = np.array([0, 1, 0]) if abs(axe[1]) < .9 else np.array([1, 0, 0]); x = np.cross(h, axe); x /= np.linalg.norm(x); y = np.cross(axe, x); t = np.linspace(0, 2 * np.pi, n + 1)[:, None]; return np.asarray(c, float) + r * (np.cos(t) * x + np.sin(t) * y)


def mire(n, sortie, traits, cadre=None, zoom=1.0, clair=1.0, textes=()):
    """traits : liste de (points n x 3, couleur, epaisseur) ; cadre en pixels de l'image v<n>.png."""
    im = Image.open(VD + "v%s.png" % n).convert("RGB"); b = cadre or (0, 0, im.width, im.height); im = im.crop(b).resize((int((b[2] - b[0]) * zoom), int((b[3] - b[1]) * zoom)), Image.LANCZOS)
    if clair != 1: im = im.point(lambda v: int(255 * (v / 255) ** clair))
    d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16)
    for P, c, e in traits: q, _ = pix(n, P); d.line([((x - b[0]) * zoom, (y - b[1]) * zoom) for x, y in q], fill=c, width=e)
    for p, t, c in textes: q, _ = pix(n, [p]); x, y = (q[0] - np.array(b[:2])) * zoom; d.ellipse((x - 3, y - 3, x + 3, y + 3), outline=c); d.text((x + 5, y - 10), t, fill=c, font=f)
    im.save(sortie); return im.size
