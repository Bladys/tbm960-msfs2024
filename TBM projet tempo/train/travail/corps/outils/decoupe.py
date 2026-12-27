# -*- coding: utf-8 -*-
"""Decoupes de photos recalees de la fonderie demontee : decoupe.py sortie.jpg colonnes cote "vue:x,y,z:largeur_px4:gamma" ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from tracef import VueF
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n, c = int(sys.argv[2]), int(sys.argv[3]); L = []; W = {}
for q in sys.argv[4:]:
    k, p, l, g = q.split(":"); p = tuple(float(v) for v in p.split(",")); l = int(l); V = W.setdefault(k, VueF(k, 4.0)); a = np.asarray(V.coupe(p, l, l)).astype(float) / 255
    lo, hi = np.percentile(a, 1), np.percentile(a, 99.3); a = np.clip((a - lo) / (hi - lo), 0, 1) ** float(g); L.append(Image.fromarray((a * 255).astype(np.uint8)).resize((c, c), Image.LANCZOS))
m = -(-len(L) // n); w = Image.new("RGB", (n * (c + 6) - 6, m * (c + 6) - 6))
for i, im in enumerate(L): w.paste(im, ((i % n) * (c + 6), (i // n) * (c + 6)))
w.save(D + "/ref/" + sys.argv[1], quality=92); print(w.size)
