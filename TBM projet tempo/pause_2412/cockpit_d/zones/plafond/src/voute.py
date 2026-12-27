# -*- coding: utf-8 -*-
"""voute.py : surface du plafond et places des pieces encastrees (repere H, pouces). Sans bpy.
Places : compensation par faisceaux de cinq vues (V0XP 1604 s, 2SUY 300 s et 421 s, N960JB x 2), ecart courant 1 pixel ; travail/mesures/faisceau5b.py.
Hauteur : surface du bloc de plafond de la zone `coque` (32,45 sur l'axe, soit la hauteur de cabine officielle de 1,22 m), reprise telle quelle."""
import json, math, os, sys
sys.dont_write_bytecode = True
import numpy as np

Y0, CB = 32.45, .01798                                # formule de coque/travail/parois.py (y_bloc)
MM = 1 / 25.4


def y_plafond(x, a):
    """Hauteur de la garniture de plafond (face vue). a' = a + CB x2 : le bloc est cintre comme le panneau superieur."""
    x, a = np.asarray(x, float), np.asarray(a, float); p = a + CB * x * x; y = np.where(p > -136.5, Y0 - .908 * ((p + 136.5) / 3.67) ** 2, Y0); y = np.where(p > -132.83, 30.209 - .098 - (p + 130.913) * math.tan(math.radians(36.8)), y); return y - np.interp(p, [-136.5, -132.83], [.0080, .00883]) * x * x


def cadre_plafond(x, a, tourne=0.0):
    """Repere local d'une piece encastree : origine sur la garniture, Z vers la cabine (bas), Y vers l'arriere, X vers la droite de l'avion (x < 0). Rend (origine H, X, Y, Z) unitaires.
    Celui qui regarde en l'air, tete vers le nez de l'avion derriere lui, voit X a droite et Y en haut."""
    h = .02; dx = float((y_plafond(x + h, a) - y_plafond(x - h, a)) / (2 * h)); da = float((y_plafond(x, a + h) - y_plafond(x, a - h)) / (2 * h)); Z = np.array([dx, -1.0, da]); Z /= np.linalg.norm(Z)
    X = np.array([-1.0, 0, 0]); X = X - (X @ Z) * Z; X /= np.linalg.norm(X); Y = np.cross(Z, X); o = np.array([x, float(y_plafond(x, a)), a]); c, s = math.cos(math.radians(tourne)), math.sin(math.radians(tourne)); return o, X * c + Y * s, Y * c - X * s, Z


def M_plafond(x, a, n=0.0, tourne=0.0):
    """Matrice (mm locaux -> H en pouces)."""
    o, X, Y, Z = cadre_plafond(x, a, tourne); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X * MM, Y * MM, Z * MM, o + Z * n * MM; return M


# centre x, centre a, puis cotes en mm : dx (travers), da (long)
PLACES = {
    "SUP_030_G": dict(x=6.90, a=-138.70, d=90.0, trou=80.0), "SUP_030_D": dict(x=-6.90, a=-138.70, d=90.0, trou=80.0),
    "SUP_028": dict(x=6.77, a=-165.30, d=90.0, trou=80.0), "SUP_029": dict(x=-6.77, a=-165.30, d=90.0, trou=80.0),
    "SUP_035": dict(x=-2.505, a=-135.62, l=31.5, h=53.0, r=5.0), "SUP_033": dict(x=-2.505, a=-138.41, l=31.5, h=52.0, r=5.0),
    "NOIR_1": dict(x=2.32, a=-136.45, l=33.0, h=16.0, r=4.0), "NOIR_2": dict(x=2.32, a=-140.70, l=33.0, h=16.0, r=4.0),
    "SUP_027": dict(x=-0.17, a=-148.30, l=14.0, h=47.0, r=2.2), "SUP_026": dict(x=-0.10, a=-153.20, l=160.0, h=105.0, ovale=True),
    "SUP_024": dict(x=7.85, a=-153.15, l=68.0, h=104.0, r=3.0, f=37.0, lune=True), "SUP_025": dict(x=-7.85, a=-153.15, l=68.0, h=104.0, r=3.0, f=37.0, lune=True)}


def contour(nom, d=0.0, pas=6.0):
    """Contour du trou, en mm dans le repere local (X vers la droite de l'avion, Y vers l'arriere), agrandi de d. Antihoraire."""
    p = PLACES[nom]
    if "trou" in p:
        r = p["trou"] / 2 + d; n = max(24, int(360 / pas)); return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    a, b = p["l"] / 2 + d, p["h"] / 2 + d
    if p.get("ovale"):                                   # superellipse : ovale des trous du haut-parleur
        n = 96; e = 2 / 2.5; return [(a * np.sign(math.cos(t)) * abs(math.cos(t)) ** e, b * np.sign(math.sin(t)) * abs(math.sin(t)) ** e) for t in 2 * np.pi * np.arange(n) / n]
    if p.get("lune"):                                    # droit a l'arriere (+Y), rond a l'avant (-Y)
        r, f = p["r"] + d, p["f"] + d; q = [(a * math.cos(t), -(b - f) - f * abs(math.sin(t))) for t in np.linspace(math.pi, 2 * math.pi, 25)]; q = [(-a * math.cos(u), -(b - f) - f * math.sin(u)) for u in np.linspace(0, math.pi, 25)]; h = [(a - r + r * math.cos(t), b - r + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)] + [(-a + r + r * math.cos(t), b - r + r * math.sin(t)) for t in np.linspace(math.pi / 2, math.pi, 7)]; return q + h
    r = p["r"] + d; return [(sx * (a - r) + r * math.cos(t), sy * (b - r) + r * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(t0 + np.linspace(0, 90, 7))]


def contour_H(nom, d=0.0, pas=6.0):
    """Le meme contour, pose sur la garniture : points (x, y, a)."""
    p = PLACES[nom]; o, X, Y, Z = cadre_plafond(p["x"], p["a"]); Q = np.array([o + (X * u + Y * v) * MM for u, v in contour(nom, d, pas)]); Q[:, 1] = y_plafond(Q[:, 0], Q[:, 2]); return Q


def ecrit(f):
    j = {"unites": "pouces, repere H (x, y, a)", "surface": "y_bloc(x, a) de coque/travail/parois.py", "jeu_mm": .5, "trous": {n: {"centre": [p["x"], round(float(y_plafond(p["x"], p["a"])), 3), p["a"]], "contour": contour_H(n).round(4).tolist()} for n, p in PLACES.items()}}
    t = f + ".neuf"; open(t, "w", encoding="utf-8").write(json.dumps(j, ensure_ascii=False, indent=1)); os.replace(t, f); print(f)


if __name__ == "__main__":
    ecrit(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sortie", "ouvertures.json"))
    for n, p in PLACES.items(): Q = contour_H(n); print("%-10s x %6.2f a %7.2f  y %.2f  boite x %.2f %.2f  a %.2f %.2f" % (n, p["x"], p["a"], y_plafond(p["x"], p["a"]), Q[:, 0].min(), Q[:, 0].max(), Q[:, 2].min(), Q[:, 2].max()))
