# -*- coding: utf-8 -*-
"""Photo de l'avion et rendu du modele au meme cadrage : t74.py sortie.jpg "vue:x,y,z:demi-largeur en pouces:gamma" ... ; centre donne dans T."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from trace import Vue
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/"
L = []
for q in sys.argv[2:]:
    n, c, demi, g = q.split(":")[:4]; c = [float(v) for v in c.split(",")]; g = float(g); dos = "vues/tout/" if q.endswith(":tout") else "vues/"
    V = Vue(n, 1.0); a, b = V.px(np.array([c, (c[0], c[1] + 1, c[2])])); u = np.hypot(*(a - b)); r = float(demi) * u; k = [int(a[0] - r), int(a[1] - r), int(a[0] + r), int(a[1] + r)]
    im = V.im.crop(k).resize((900, 900), Image.LANCZOS); R = Image.open(D + dos + "r_%s.png" % n).convert("RGB"); f = R.width / V.im.width; ren = R.crop([int(x * f) for x in k]).resize((900, 900), Image.LANCZOS)
    A = np.asarray(im).astype(float); m = A.sum(2) > 0; lo, hi = np.percentile(A[m], 1), np.percentile(A[m], 99); im = Image.fromarray((np.clip((A - lo) / (hi - lo), 0, 1) ** g * 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.text((8, 8), "%s %.0f px/in" % (n, u), fill=(255, 0, 0))
    L.append((im, ren))
w = Image.new("RGB", (1806, len(L) * 906))
for i, (x, y) in enumerate(L): w.paste(x, (0, i * 906)); w.paste(y, (906, i * 906))
w.save(D + "ref/" + sys.argv[1], quality=92); print(w.size)
