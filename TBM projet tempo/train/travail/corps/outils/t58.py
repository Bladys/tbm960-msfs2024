# -*- coding: utf-8 -*-
"""Arriere de la boite : lecture des points de w35.jpg (vue B, coin haut gauche de la planche) sur le plan du flanc ou sur un cylindre."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
def lecteur(v, c, l, rot, cams=None):
    if cams:
        J = json.load(open(H + "/../ref/" + cams)); Ry.F0 = J["f"]; Ry.CAMS = {k: (np.array(q["R"]), np.array(q["C"])) for k, q in J["cams"].items()}
    # la planche a ete decoupee avec les cameras du moment : centre projete avec elles
    p = np.array(Ry.proj(v, c)) * 4; x0, y0 = int(p[0] - l / 2), int(p[1] - l / 2); k = l / (780 * 2000 / 2358)
    def brut(X, Y):
        X, Y = X * k, Y * k
        x, y = (Y, l - X) if rot == -90 else (l - Y, X)
        return (x0 + x) / 4, (y0 + y) / 4
    return brut
def cyl(v, q, R):
    C, d = Ry.rayon(v, *q); A = d[0] ** 2 + d[2] ** 2; B = 2 * (C[0] * d[0] + C[2] * d[2]); c = C[0] ** 2 + C[2] ** 2 - R * R; D = B * B - 4 * A * c
    return None if D < 0 else C + (-B - np.sqrt(D)) / 2 / A * d
if __name__ == "__main__":
    b = lecteur("B", (2.4, 15.8, -.6), 1000, -90)
    print("verification : trous de la nervure et axe en B", [np.round(Ry.proj("B", (.21, y, 2.7)), 1) for y in (16.4, 18.05)])
    print("flanc plat, plan X = 2.55")
    for n, X, Y in (("haut gauche", 95, 140), ("haut", 170, 125), ("haut droit", 260, 130), ("marche", 280, 150), ("coin", 345, 175), ("arriere", 345, 300), ("arriere bas", 345, 440), ("courbe", 330, 485), ("courbe", 300, 515), ("courbe", 270, 540), ("courbe bas", 250, 575), ("avant haut", 50, 215), ("avant", 50, 350), ("avant bas", 45, 480), ("bas", 110, 545)): print("  %-12s Y %.2f  Z %.2f" % (n, *Ry.sur_x("B", *b(X, Y), 2.55)[1:]))
    for R in (2.36, 2.5):
        print("cylindre r", R)
        for n, X, Y in (("chanfrein", 370, 300), ("chanfrein", 370, 440), ("ligne", 400, 390), ("ligne", 470, 360), ("ligne", 560, 330), ("ligne", 640, 300), ("creux", 420, 260), ("bord bas", 300, 572), ("bord bas", 400, 562), ("bord bas", 500, 542), ("bord bas", 640, 495)):
            p = cyl("B", b(X, Y), R); print("  %-10s" % n, None if p is None else np.round(p, 2))
