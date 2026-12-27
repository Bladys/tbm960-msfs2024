# -*- coding: utf-8 -*-
"""Pose le plan du constructeur (traits rouges) sur un rendu en projection droite de voir.py (ortho=1).
python plan.py <rendu.png> vue=D|AV|AR centre=x,y,a large=58 [sortie=fichier.png] [force=1]
  D : vue de droite (dir=-1,0,0 : a vers la droite de l'image) ; AV : vue de l'avant (dir=0,0,1 : gauche du chariot a droite de l'image) ; AR : vue de l'arriere (dir=0,0,-1).
centre et large : les memes que ceux donnes a voir.py (pouces). Le plan : 1,426 mm par pixel, sol a la ligne 655 ; axe des vues : colonne 1077,5 (a = 0), 250 (x = 0, avant), 1858,5 (x = 0, arriere)."""
import os, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); Q = dict(a.split("=", 1) for a in sys.argv[2:]); f = sys.argv[1]; R = Image.open(f).convert("RGB"); W, H = R.size; L = float(Q["large"]) * 25.4; c = [float(v) * 25.4 for v in Q["centre"].split(",")]
P = np.asarray(Image.open(os.path.join(ICI, "..", "refs", "plan_gb23.png")).convert("L"), float); E = 1.426; v = Q["vue"]; col, u0, s = {"D": (1077.5, c[2], 1), "AV": (250.0, c[0], 1), "AR": (1858.5, c[0], -1)}[v]; bornes = {"D": (610, 1540), "AV": (20, 475), "AR": (1630, 2085)}[v]
px, py = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); u = s * u0 + (px - W / 2) * L / W; h = c[1] - (py - H / 2) * L / W      # u : coordonnee vers la droite de l'image, mm
X = col + u / E; Y = 655 - h / E; ok = (X > bornes[0]) & (X < bornes[1]) & (Y > 60) & (Y < 662); x = np.clip(X, 0, P.shape[1] - 2); y = np.clip(Y, 0, P.shape[0] - 2); i, j = x.astype(int), y.astype(int); fx, fy = x - i, y - j
t = (P[j, i] * (1 - fx) + P[j, i + 1] * fx) * (1 - fy) + (P[j + 1, i] * (1 - fx) + P[j + 1, i + 1] * fx) * fy; k = np.where(ok, np.clip((255 - t) / 255, 0, 1), 0)[..., None] * float(Q.get("force", .85))
Image.fromarray((np.asarray(R, float) * (1 - k) + np.array([255, 0, 40]) * k).astype(np.uint8)).save(Q.get("sortie", f[:-4] + "_plan.png")); print("ecrit", Q.get("sortie", f[:-4] + "_plan.png"))
