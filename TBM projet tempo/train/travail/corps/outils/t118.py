# -*- coding: utf-8 -*-
"""Anneau usine du col : cercles de rayon donne au niveau du dessus, reportes sur T, F, R, A, B."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from PIL import Image, ImageDraw
from t71 import case, image, D
from t114 import vers
S.CAMS = S.charge("sym")
def cercle(y, r): t = np.linspace(0, 2 * np.pi, 181); return np.stack([r * np.sin(t), np.full(181, y), r * np.cos(t)], 1)
Q = ["T:0,29.45,0:2400:0", "R:0,28.9,-1.8:1500:90", "A:-1.8,28.9,0:1500:90", "F:0,28.9,1.8:1500:-90"]; w = Image.new("RGB", (2000, 2000))
for i, q in enumerate(Q):
    im = image(q); d = ImageDraw.Draw(im)
    for y, r, c in ((29.45, 1.85, (0, 255, 60)), (29.45, 1.95, (255, 220, 0)), (29.45, 2.07, (255, 60, 220)), (29.2, 1.95, (0, 200, 255))): d.line([tuple(v) for v in vers(q, cercle(y, r))], fill=c, width=2)
    w.paste(im, (1000 * (i % 2), 1000 * (i // 2)))
w.save(D + "w152.jpg", quality=92)
