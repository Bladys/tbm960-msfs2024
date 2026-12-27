# -*- coding: utf-8 -*-
"""Reporte des lignes de l'espace sur les photos agrandies : t114.py sortie.jpg "vue:x,y,z:largeur:rot" ... ; les lignes sont dans le dictionnaire L (repere de la fonderie recalee)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from PIL import Image, ImageDraw
from t71 import case, image, D
S.CAMS = S.charge("sym")
G = ((13.0, 23.45, 23.80, 24.06, 24.28, 24.47, 24.65, 24.85, 25.22, 25.67, 25.90, 26.16, 26.35, 26.46), (1.87, 1.87, 1.885, 1.935, 2.00, 2.09, 2.24, 2.46, 2.93, 3.50, 3.80, 4.20, 4.72, 5.40))
FG = lambda y: np.interp(y, (20, 24.0, 24.30, 24.50, 24.65, 24.80, 25.0, 28.6), (.225, .225, .205, .215, .26, .375, .56, 3.98))
def vers(q, P):
    k, V, x0, y0, l, rot = case(q); p = S.proj(k, P) * 4; X, Y = p[:, 0] - x0, p[:, 1] - y0; X, Y = {-90: (l - Y, X), 90: (Y, l - X), 0: (X, Y), 180: (l - X, l - Y)}[rot]; return np.stack([X, Y], 1) * 1000 / l
y = np.linspace(24.0, 26.3, 24); xg = np.interp(y, *G)
ARR_D = np.array([(-3.78, 25.88, .96), (-3.61, 25.76, .74), (-3.34, 25.54, .38), (-3.06, 25.32, .04), (-2.77, 25.10, -.33), (-2.48, 24.87, -.71), (-2.30, 24.71, -.95), (-2.19, 24.59, -1.17)])
ARR_G = np.array([(3.87, 25.95, .91), (3.70, 25.82, .72), (3.36, 25.56, .31), (3.0, 25.28, -.13), (2.64, 24.99, -.61), (2.45, 24.84, -.86), (2.26, 24.66, -1.14), (2.07, 24.43, -1.40)])
L = dict(av_d=(np.stack([-xg, y, FG(y)], 1), (0, 255, 60)), av_g=(np.stack([xg, y, FG(y)], 1), (0, 255, 60)), ar_d=(ARR_D, (255, 60, 220)), ar_g=(ARR_G, (255, 60, 220)))
if __name__ == "__main__":
    N = len(sys.argv) - 2; w = Image.new("RGB", (1000 * N, 1000 * 2))
    for i, q in enumerate(sys.argv[2:]):
        a = image(q); b = a.copy(); d = ImageDraw.Draw(b)
        for P, c in L.values(): d.line([tuple(v) for v in vers(q, P)], fill=c, width=2); [d.ellipse([v[0] - 4, v[1] - 4, v[0] + 4, v[1] + 4], outline=c) for v in vers(q, P)]
        w.paste(a, (1000 * i, 0)); w.paste(b, (1000 * i, 1000))
    w.save(D + sys.argv[1], quality=92); print(w.size)
