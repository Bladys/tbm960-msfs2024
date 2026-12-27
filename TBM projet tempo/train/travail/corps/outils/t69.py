# -*- coding: utf-8 -*-
"""Eclat de peinture du ventre droit, vu sur deux photos (A et F) : agrandissements pour apparier des points."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
from PIL import Image, ImageDraw
from tracef import VueF
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/"
CAS = dict(A=((-1.4, 16.1, 1.7), 560, 90), F=((-1.4, 16.1, 1.7), 560, -90))
def case(k):
    c, l, rot = CAS[k]; V = VueF(k, 4.0); q = V.px([c])[0]; x0, y0 = int(q[0] - l / 2), int(q[1] - l / 2); return V, x0, y0, l, rot
def brut(k, X, Y, t=1000):
    """Pixel de la planche (case de t) -> pixel de la photo 1280."""
    V, x0, y0, l, rot = case(k); X, Y = X * l / t, Y * l / t; x, y = (Y, l - X) if rot == -90 else (l - Y, X); return (x0 + x) / 4, (y0 + y) / 4
if __name__ == "__main__":
    L = []
    for k in "AF":
        V, x0, y0, l, rot = case(k); im = V.im.crop((x0, y0, x0 + l, y0 + l)).rotate(rot, expand=True).resize((1000, 1000), Image.LANCZOS); A = np.asarray(im).astype(float); lo, hi = np.percentile(A, 1), np.percentile(A, 99); im = Image.fromarray((np.clip((A - lo) / (hi - lo), 0, 1) ** .8 * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for g in range(100, 1000, 100): d.line([(g, 0), (g, 8)], fill=(255, 0, 0)); d.line([(0, g), (8, g)], fill=(255, 0, 0)); d.text((g + 2, 0), str(g), fill=(255, 0, 0)); d.text((10, g - 6), str(g), fill=(255, 0, 0))
        L.append(im)
    w = Image.new("RGB", (2006, 1000)); w.paste(L[0], (0, 0)); w.paste(L[1], (1006, 0)); w.save(D + "w44.jpg", quality=93); print(w.size)
