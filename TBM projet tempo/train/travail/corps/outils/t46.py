# -*- coding: utf-8 -*-
"""Fenetre entre le support du phare et le collier : contraste pousse, pour voir si un bossage s'y trouve."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from trace import Vue
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"
V = Vue("7b222a", 1.0); p0 = V.px(np.array([(.40, 18.4, 2.6)]))[0]; p1 = V.px(np.array([(1.75, 16.0, 2.6)]))[0]; print(p0, p1)
b = [int(p0[0]), int(p0[1]), int(p1[0]), int(p1[1])]; A = np.asarray(V.im.crop(b)).astype(float); print(A.shape)
for q in ((70, 100, 20), (40, 60, 20), (90, 80, 15), (60, 130, 15), (150, 190, 20), (100, 210, 20)):
    x, y, r = q; z = A[y - r // 2:y + r // 2, x - r // 2:x + r // 2].reshape(-1, 3); print("moyenne", q, z.mean(0).round(0), z.std(0).round(1))
C = np.clip((A - 70) / (175 - 70), 0, 1) * 255; im = Image.fromarray(C.astype(np.uint8)); im0 = Image.fromarray(A.astype(np.uint8)); k = 900 / im.width; w = Image.new("RGB", (1806, int(im.height * k)))
for i, q in enumerate((im0, im)): w.paste(q.resize((900, int(q.height * k)), Image.LANCZOS), (i * 906, 0))
w.save(R + "w27.jpg", quality=93); print(w.size)
