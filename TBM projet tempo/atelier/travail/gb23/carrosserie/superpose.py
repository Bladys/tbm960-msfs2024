# -*- coding: utf-8 -*-
"""Photo du constructeur et rendu : côte à côte, et contours du rendu en rouge sur la photo.  py superpose.py <rendu.png> <sortie.png> [x0 y0 w h] [zoom]"""
import sys, numpy as np
from PIL import Image, ImageFilter
r, s = sys.argv[1:3]; B = [int(v) for v in sys.argv[3:7]] or [0, 0, 1649, 1145]; z = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
P = Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gb23/refs/photo_gb23.png").convert("RGB"); W, H = P.size; R = Image.open(r).convert("RGBA").resize((W, H), Image.LANCZOS)
g = np.asarray(Image.alpha_composite(Image.new("RGBA", R.size, (255, 255, 255, 255)), R).convert("RGB"), float); e = np.zeros((H, W))
for c in range(3): gy, gx = np.gradient(g[..., c]); e = np.maximum(e, np.hypot(gx, gy))
e = np.clip((e - 8) / 22, 0, 1)[..., None]; p = np.asarray(P, float); o = p * (1 - e) + np.array([255, 0, 40]) * e; box = (B[0], B[1], B[0] + B[2], B[1] + B[3])
L = [Image.fromarray(q.astype("uint8")).crop(box) for q in (p, g, o)]; L = [q.resize((int(B[2] * z), int(B[3] * z)), Image.LANCZOS) for q in L]; w, h = L[0].size
I = Image.new("RGB", (w * len(L) + 8 * (len(L) - 1), h), (40, 40, 40))
for i, q in enumerate(L): I.paste(q, (i * (w + 8), 0))
I.save(s); print(I.size)
