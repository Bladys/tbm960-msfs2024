# -*- coding: utf-8 -*-
"""cam_photo.py : cameras calees -> brouillon/cams.json (pour Blender) et recadrages redresses (sans distorsion) brouillon/ph_<nom>.jpg."""
import json, os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
import photos as PH, cales as CA
from voir import RB
Image.MAX_IMAGE_PIXELS = None; ICI = os.path.dirname(os.path.abspath(__file__)) + "/"
def cam(n):
    if n in PH.CAMS:
        c = PH.CAMS[n]; M = PH.R.from_rotvec(c[3:6]).as_matrix() @ PH.S0; o = PH.P2H(c[:3])[0]; ax = [(PH.P2H(c[:3] + M[i])[0] - o) for i in range(3)]; return o, ax, c[6], c[7], c[8], c[9], c[10], PH.C + PH.FIC[n]
    v = CA.CAL[n]; M = CA.R.from_rotvec(v[3:6]).as_matrix() @ CA.S0; return v[:3], list(M), v[6], v[7], v[8], v[9], 0., RB + CA.PTS[n][0]
VUES = {"B": ("B", 1950, 950, 3750, 2700, 1100), "Bpom": ("B", 2280, 1020, 3560, 2150, 1200), "E": ("E", 2850, 2560, 4180, 3560, 1330), "Epom": ("E", 3650, 2600, 4150, 3100, 1000), "J": ("J", 200, 0, 900, 647, 1000), "V": ("V", 90, 0, 760, 500, 1000), "Z": ("Z", 250, 130, 950, 640, 1000), "D": ("D", 1500, 1900, 2500, 2900, 1000), "G": ("G", 640, 640, 880, 1000, 700)}
if __name__ == "__main__":
    J = {}
    for k, (n, x0, y0, x1, y1, W) in VUES.items():
        o, ax, f, cx, cy, k1, k2, fic = cam(n); s = W / (x1 - x0); H = int(round((y1 - y0) * s)); X, Y = np.meshgrid((np.arange(W) + .5) / s + x0, (np.arange(H) + .5) / s + y0); x, y = (X - cx) / f, (Y - cy) / f; r2 = x * x + y * y; g = 1 + k1 * r2 + k2 * r2 * r2; I = np.asarray(Image.open(fic).convert("RGB"), np.float32); u, v = cx + f * x * g, cy + f * y * g
        O = np.stack([map_coordinates(I[..., c], [v - .5, u - .5], order=1, mode="constant") for c in range(3)], -1); Image.fromarray(O.clip(0, 255).astype(np.uint8)).save(ICI + "../brouillon/ph_%s.jpg" % k, quality=93); J[k] = dict(o=list(map(float, o)), x=list(map(float, ax[0])), y=list(map(float, ax[1])), z=list(map(float, ax[2])), f=float(f * s), cx=float((cx - x0) * s), cy=float((cy - y0) * s), W=W, H=H); print(k, I.shape, "->", W, H, "oeil", np.round(o, 1), "f", round(f * s))
    json.dump(J, open(ICI + "../brouillon/cams.json", "w"))
