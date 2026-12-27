# -*- coding: utf-8 -*-
"""Agrandissements gradues autour d'un point du repere T sur plusieurs vues : t71.py sortie.jpg "vue:x,y,z:largeur:rot" ..."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
from PIL import Image, ImageDraw
from tracef import VueF
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/"
def case(q):
    k, c, l, rot = q.split(":"); c = tuple(float(v) for v in c.split(",")); l, rot = int(l), int(rot); V = VueF(k, 4.0); p = V.px([c])[0]; return k, V, int(p[0] - l / 2), int(p[1] - l / 2), l, rot
def brut(q, X, Y, t=1000):
    k, V, x0, y0, l, rot = case(q); X, Y = X * l / t, Y * l / t; x, y = {-90: (Y, l - X), 90: (l - Y, X), 0: (X, Y), 180: (l - X, l - Y)}[rot]; return (x0 + x) / 4, (y0 + y) / 4
def image(q, t=1000, gamma=.8):
    k, V, x0, y0, l, rot = case(q); im = V.im.crop((x0, y0, x0 + l, y0 + l)).rotate(rot, expand=True).resize((t, t), Image.LANCZOS); A = np.asarray(im).astype(float); lo, hi = np.percentile(A, 1), np.percentile(A, 99); im = Image.fromarray((np.clip((A - lo) / (hi - lo), 0, 1) ** gamma * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in range(100, t, 100): d.line([(g, 0), (g, 8)], fill=(255, 0, 0)); d.line([(0, g), (8, g)], fill=(255, 0, 0)); d.text((g + 2, 0), str(g), fill=(255, 0, 0)); d.text((10, g - 6), str(g), fill=(255, 0, 0))
    d.text((20, 20), q, fill=(255, 0, 0)); return im
if __name__ == "__main__":
    L = [image(q) for q in sys.argv[2:]]; w = Image.new("RGB", (len(L) * 1000, 1000))
    for i, im in enumerate(L): w.paste(im, (i * 1000, 0))
    w.save(D + sys.argv[1], quality=93); print(w.size)
