# -*- coding: utf-8 -*-
"""Livree Raystudio contre textures de base : part de pixels vraiment differents (ecart > 3 niveaux sur 255)."""
import os, glob, sys, json
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ICI = os.path.dirname(os.path.abspath(__file__)); P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/"
fj = ICI + "/doublons.json"; R = json.load(open(fj)) if os.path.exists(fj) else {}
L = sorted(glob.glob(P + "texture.RAYSTUDIO_N530VX/*.png")); a, b = int(sys.argv[1]), int(sys.argv[2])
for f in L[a:b]:
    n = os.path.basename(f); g = P + "texture/" + n
    if not os.path.exists(g): print(n, "sans base"); continue
    A, B = Image.open(f), Image.open(g)
    if A.size != B.size or A.mode != B.mode: print(n, A.size, A.mode, B.size, B.mode, "taille ou mode different"); A = A.convert("RGB"); B = B.convert("RGB").resize(A.size)
    A, B = np.asarray(A).astype(np.int16), np.asarray(B).astype(np.int16); d = np.abs(A - B); d = d if d.ndim == 2 else d.max(2); r = dict(diff=float((d > 3).mean()), max=int(d.max()), octets=[os.path.getsize(f), os.path.getsize(g)], taille=A.shape[1]); R[n] = r
    if r["diff"] > 0: y, x = np.nonzero(d > 3); r["zone"] = [int(x.min()), int(y.min()), int(x.max()), int(y.max())]
    print("%-36s %5d px  %6.2f %% de pixels differents (ecart max %d) %s" % (n, r["taille"], 100 * r["diff"], r["max"], r.get("zone")), flush=True)
json.dump(R, open(fj, "w")); print(len(L))
