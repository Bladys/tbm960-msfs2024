# -*- coding: utf-8 -*-
"""Apercu de la livree sans cuisson : planche photo | livree calculee par decoration.py aux memes pixels | melange.
python livree.py <dossier src> <dossier des pos_<vue>.npz> <vues> [zoom=x0,y0,x1,y1 en fractions] [plat=1 : sans ombrage]      -> l_<vue>.jpg"""
import sys, os, json
import numpy as np
from PIL import Image
SRC, D, VUES = sys.argv[1:4]; Q = dict(a.split("=", 1) for a in sys.argv[4:]); sys.dont_write_bytecode = True; sys.path.insert(0, SRC); os.chdir(SRC)
import decoration as DC
from finitions import F
PEINTES = ("fuselage_ext", "ventre_ext", "vis_peinte"); RAC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/vues_fus/"
for v in VUES.split(","):
    z = np.load(os.path.join(D, "pos_%s.npz" % v)); W, H = int(z["W"]), int(z["H"]); X, N, I = z["X"], z["N"], z["I"]; noms = [str(n) for n in z["noms"]]; C = np.full((W * H, 3), .30, np.float32); p = np.isin(I, [i for i, n in enumerate(noms) if n in PEINTES]); q = np.nonzero(p)[0]
    for i in range(0, len(q), 400000): j = q[i:i + 400000]; C[j] = DC.couleur(X[j].astype(float), .05)[0]
    for i, n in enumerate(noms):
        if n not in PEINTES and n in F: C[I == i] = F[n][0]
    s = 1.0 if Q.get("plat") else .42 + .75 * np.clip(N @ np.array([0.0, .8, .6]), 0, 1); C = C * (s[:, None] if not np.isscalar(s) else s); C[I == 65535] = (.45, .52, .6); C = np.clip(C, 0, 1); im = np.where(C <= .0031308, C * 12.92, 1.055 * C ** (1 / 2.4) - .055).reshape(H, W, 3); im = Image.fromarray((im * 255).astype(np.uint8)); ph = Image.open(RAC + v + ".jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    if "zoom" in Q:
        b = [float(t) for t in Q["zoom"].split(",")]; b = (int(b[0] * W), int(b[1] * H), int(b[2] * W), int(b[3] * H)); g = 1000 / (b[2] - b[0]); T = (1000, int((b[3] - b[1]) * g)); im, ph = im.crop(b).resize(T, Image.NEAREST), ph.crop(b).resize(T, Image.LANCZOS)
    L = [ph, im, Image.blend(ph, im, .5)]; o = Image.new("RGB", (sum(t.width for t in L) + 16, L[0].height)); x = 0
    for t in L: o.paste(t, (x, 0)); x += t.width + 8
    f = os.path.join(D, "l_%s.jpg" % v); o.save(f, quality=90); print(f, o.size)
