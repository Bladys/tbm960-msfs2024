# -*- coding: utf-8 -*-
"""Candidats de position des butees, traces sur quatre photos."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from trace import Vue
u, n, o = np.array([.469, .883]), np.array([.883, -.469]), np.array([.278, -.148])
def P(r, d): return o + u * r + n * d
def bloc(r1): return [P(r1 - .39, .02), P(r1, .02), P(r1 + .062, .082), P(r1 + .062, .28), P(r1 - .06, .28), P(r1 - .06, .20), P(r1 - .39, .20)]
CAND = {"D r3.10": (3.10, 14.645, 15.245, (0, 255, 60)), "C r3.32": (3.32, 14.54, 15.13, (255, 0, 255))}
Z = {"6prd11": [(140, 120, 320, 300), (770, 110, 950, 290)], "gar_haut": [(330, 620, 530, 820), (620, 620, 820, 820)], "lksn93": None, "ydy4d3": None}
for v, zones in Z.items():
    V = Vue(v, 5.0)
    for nom, (r1, y0, y1, c) in CAND.items():
        for s in (1, -1):
            B = bloc(r1); Q = [np.array([s * x, y, z]) for y in (y0, y1) for x, z in B]
            for y in (y0, y1): V.ligne([(s * x, y, z) for x, z in B + B[:1]], c, 2)
            for x, z in B: V.ligne([(s * x, y0, z), (s * x, y1, z)], c, 2)
    if zones is None:
        s = -1 if v == "lksn93" else 1; q = V.px([(s * 2.2, 14.9, 2.5)])[0] / 5; zones = [(q[0] - 90, q[1] - 90, q[0] + 90, q[1] + 90)]
    for i, z in enumerate(zones): V.sauve("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/x_%s_%d.jpg" % (v, i), z)
