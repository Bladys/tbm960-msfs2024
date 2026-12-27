import sys; sys.path[:0] = [sys.argv[1], sys.argv[2]]
import numpy as np, cotes_aile as G
from cotes_aile import y_haut, y_bas
for x in (31, 40, 60, 73.8, 90, 113, 130, 148.6, 160, 172.3, 185, 196):
    P = G.ligne_bielles(float(x)); a = float(P[2]); X = np.array([x]); h, b = float(y_haut(X, np.array([a]))[0]), float(y_bas(X, np.array([a]))[0]); al = float(G.LONGERON_AR(x)); lb = float(G.LEVRE_B(x)); l = float(G.LEVRE(x))
    hl, bl = float(y_haut(X, np.array([al]))[0]), float(y_bas(X, np.array([al]))[0]); T = float(y_haut(X, np.array([lb]))[0] - y_bas(X, np.array([lb]))[0])
    print("x %6.1f bielle a %.2f prof sous extrados %.2f  au-dessus intrados %.2f | T longeron %.2f T levre_b %.2f | longeron a %.2f levre_b %.2f levre %.2f | spoiler %.2f %.2f" % (x, a, h - P[1], P[1] - b, hl - bl, T, al, lb, l, float(G.SPOILER_AV(x)), float(G.SPOILER_AR(x))))
