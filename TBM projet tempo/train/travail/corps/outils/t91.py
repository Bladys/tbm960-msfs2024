# -*- coding: utf-8 -*-
"""Agrandissement gradue d'une photo du 960 : t91.py sortie.jpg "vue:x,y,z:demi-largeur:gamma" ... ; affiche l'origine et l'echelle pour revenir aux pixels de la vue."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from trace import Vue
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/"
def cadre(q):
    n, c, demi = q.split(":")[:3]; c = [float(v) for v in c.split(",")]; V = Vue(n, 1.0); a, b = V.px(np.array([c, (c[0], c[1] + 1, c[2])])); u = np.hypot(*(a - b)); r = float(demi) * u; return n, V, int(a[0] - r), int(a[1] - r), 2 * r
def vers_photo(q, X, Y, t=1000):
    """Pixel de la photo entiere (camera de la vue) pour un point lu sur la planche."""
    n, V, x0, y0, l = cadre(q); return (x0 + X * l / t) / V.k + V.v["x0"], (y0 + Y * l / t) / V.k + V.v["y0"]
if __name__ == "__main__":
    L = []
    for q in sys.argv[2:]:
        n, V, x0, y0, l = cadre(q); g = float(q.split(":")[3]) if q.count(":") > 2 else 1.0; im = V.im.crop((x0, y0, int(x0 + l), int(y0 + l))).resize((1000, 1000), Image.LANCZOS); A = np.asarray(im).astype(float); m = A.sum(2) > 0; lo, hi = np.percentile(A[m], 1), np.percentile(A[m], 99)
        im = Image.fromarray((np.clip((A - lo) / (hi - lo), 0, 1) ** g * 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.text((20, 20), q, fill=(255, 0, 0))
        for g in range(100, 1000, 100): d.line([(g, 0), (g, 8)], fill=(255, 0, 0)); d.line([(0, g), (8, g)], fill=(255, 0, 0)); d.text((g + 2, 0), str(g), fill=(255, 0, 0)); d.text((10, g - 6), str(g), fill=(255, 0, 0))
        L.append(im)
    w = Image.new("RGB", (len(L) * 1000, 1000))
    for i, im in enumerate(L): w.paste(im, (i * 1000, 0))
    w.save(D + sys.argv[1], quality=93); print(w.size)
