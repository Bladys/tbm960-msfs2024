# -*- coding: utf-8 -*-
"""lecture de points de la photo avec la caméra calée : plan x = cte -> (h, a) ; py lis_photo.py"""
import json, numpy as np
C = json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gb23/carrosserie/camera_photo.json")); R = np.array(C["R"]); t = np.array(C["t"]); f, cx, cy = C["f"], C["cx"], C["cy"]; o = -R.T @ t
def proj(X): c = np.atleast_2d(np.asarray(X, float)) @ R.T + t; return np.stack([cx + f * c[:, 0] / c[:, 2], cy + f * c[:, 1] / c[:, 2]], 1)
def plan(uv, n, p): r = R.T @ np.array([(uv[0] - cx) / f, (uv[1] - cy) / f, 1.0]); n = np.asarray(n, float); return o + r * (n @ (np.asarray(p, float) - o)) / (n @ r)
flanc = lambda uv, x=-218: plan(uv, (1, 0, 0), (x, 0, 0))
if __name__ == "__main__":
    z = lambda x, y: (1150 + x / 5, 830 + y / 5)
    print("tôle (plan x -218), h a :")
    for n, q in {"coin bas avant": (385, 772), "bord bas ar": (0, 742), "oblique milieu": (478, 600), "coin haut oblique": (582, 432)}.items(): X = flanc(z(*q)); print("  %-20s h %.1f a %.1f" % (n, X[1], X[2]))
    print("bas de la ligne noire (plan x -218) :")
    for n, q in {"bas ar": (0, 782), "coin": (420, 838), "oblique milieu": (545, 610), "coin haut": (640, 470)}.items(): X = flanc(z(*q)); print("  %-20s h %.1f a %.1f" % (n, X[1], X[2]))
    H, I = np.array([-218, 275, 410.]), np.array([-55, 275, 532.5]); e = I - H; e /= np.linalg.norm(e); n = np.cross(e, (0, 1, 0))
    print("bandeau (plan vertical H-I) :")
    for nom, q in {"haut oblique": (582, 432), "bord a 1/3": (900, 325), "bord a 2/3": (1250, 190), "bout": (1530, 85)}.items(): X = plan(z(*q), n, H); print("  %-16s x %.1f h %.1f a %.1f" % (nom, *X))
    print("tube, silhouette extérieure (plan x -213) :")
    for nom, q in {"longeron bas ar": (0, 905), "longeron bas 250": (250, 955), "coude bas": (400, 925), "oblique bas": (480, 830), "oblique milieu": (590, 680), "oblique haut": (680, 545)}.items(): X = flanc(z(*q), -213); print("  %-18s h %.1f a %.1f" % (nom, X[1], X[2]))
    print("tube, limite avec le noir (plan x -213) :")
    for nom, q in {"longeron haut ar": (0, 835), "longeron haut 250": (250, 850)}.items(): X = flanc(z(*q), -213); print("  %-18s h %.1f a %.1f" % (nom, X[1], X[2]))
