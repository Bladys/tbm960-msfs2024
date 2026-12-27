# -*- coding: utf-8 -*-
"""verifie_vert.py <carte _NORM.png>... : le vert d'une carte de normales est-il bien a la mode DirectX (celle du jeu) ? Sans Blender, sans maillage.

Un relief a une hauteur h : la carte vaut (-dh/dx, -dh/dy, 1), y vers le bas en DirectX, vers le haut en OpenGL. La derivee croisee de h etant unique, d(rouge)/dy et d(vert)/dx sont egaux en DirectX, opposes en OpenGL. Rend la correlation : +1 DirectX, -1 OpenGL ; par bandes de finesse (grain, details, formes)."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ND
Image.MAX_IMAGE_PIXELS = None


def mesure(f, echelles=(0, 1.5, 4)):
    a = np.asarray(Image.open(f).convert("RGB"), np.float32)[..., :3] / 127.5 - 1; z = np.maximum(a[..., 2], .2); p, q = a[..., 0] / z, a[..., 1] / z; r = []
    for s in echelles:
        P, Q = (ND.gaussian_filter(p, s), ND.gaussian_filter(q, s)) if s else (p, q); u = P[2:, 1:-1] - P[:-2, 1:-1]; v = Q[1:-1, 2:] - Q[1:-1, :-2]; m = np.hypot(u, v); k = (m > np.quantile(m, .9)) & (m < np.quantile(m, .9995)); r.append(float((u[k] * v[k]).sum() / max(np.sqrt((u[k] ** 2).sum() * (v[k] ** 2).sum()), 1e-12)))
    return r


if __name__ == "__main__":
    for f in sys.argv[1:]:
        r = mesure(f); print("%-30s grain %+.2f, details %+.2f, formes %+.2f : %s" % (os.path.basename(f), *r, "DirectX" if min(r) > .1 else "INVERSE (OpenGL)" if max(r) < -.1 else "a regarder"), flush=True)
