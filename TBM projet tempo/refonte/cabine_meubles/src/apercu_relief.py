# -*- coding: utf-8 -*-
"""Eclairage rasant d'un morceau de la carte de relief, pour juger les rides sans Blender : apercu_relief.py <dossier de travail> <sortie.png> [x,y,w,h en part de la planche] [forces=1,2,3]"""
import sys, os, subprocess
import numpy as np
from PIL import Image
D, S = sys.argv[1:3]; O = dict(x.split("=", 1) for x in sys.argv[3:] if "=" in x); z = [float(v) for v in O.get("cadre", "0,0,1,1").split(",")]; ICI = os.path.dirname(os.path.abspath(__file__)); L = []
for f in O.get("forces", "1").split(","):
    subprocess.run([sys.executable, "-X", "utf8", "-B", os.path.join(ICI, "relief_meubles.py"), D], env=dict(os.environ, RELIEF=f), check=True, stdout=subprocess.DEVNULL); n = np.asarray(Image.open(os.path.join(D, "meubles_normale.png")).convert("RGB"), np.float32) / 255 * 2 - 1; c = np.asarray(Image.open(os.path.join(D, "meubles_couleur.png")).convert("RGB"), np.float32) / 255; H = n.shape[0]; a, b, w, h = [int(v * H) for v in z]; n, c = n[b:b + h, a:a + w], c[b:b + h, a:a + w]; l = np.array([.80, -.35, .48]); l /= np.linalg.norm(l); d = np.clip(n @ l, 0, 1); v = np.array([0, 0, 1.0]); q = (l + v) / np.linalg.norm(l + v); s = np.clip(n @ q, 0, 1) ** 18; L.append(np.clip((c ** 2.2 * (d[..., None] * 1.7 + .12) + .10 * s[..., None]) ** (1 / 2.2) * 255, 0, 255).astype(np.uint8))
Image.fromarray(np.hstack(L)).save(S); print(S, np.hstack(L).shape)
