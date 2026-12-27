# -*- coding: utf-8 -*-
"""Silhouette de la vue gauche de reference et du notre, station par station ; landmarks."""
import numpy as np
from PIL import Image
import avion as A, rendu as R
from mesure_ref import V, rouge
I = np.asarray(Image.open(V + "01_Gauche.png").convert("RGB")).astype(int); G = I.min(2) < 200
print("bords x :", np.nonzero(G.sum(0) > 3)[0][[0, -1]], " y :", np.nonzero(G.sum(1) > 3)[0][[0, -1]])
from mesure_ref import runs
for x in range(200, 3700, 100):
    q = [(a, b) for a, b in runs(G[:, x]) if b - a >= 6]; print("%5d" % x, " ".join("%d-%d" % t for t in q[:9]))
