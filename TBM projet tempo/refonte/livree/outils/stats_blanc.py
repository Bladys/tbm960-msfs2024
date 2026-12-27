# -*- coding: utf-8 -*-
"""Que valent les pixels clairs des textures de Noir_Integral ? couleur, rugosite, metal"""
import sys
import numpy as np
from PIL import Image
import rendu as R
for t in sys.argv[1:]:
    A_ = Image.open(R.NOIR + "/TBM960_%s_ALBD.png" % t).convert("RGB"); C = Image.open(R.NOIR + "/TBM960_%s_COMP.png" % t).convert("RGB"); n = 1024
    a = np.asarray(A_.resize((n, n), Image.NEAREST)).astype(int); c = np.asarray(C.resize((n, n), Image.NEAREST)).astype(int); l = a.mean(2); s = a.max(2) - a.min(2); print("==", t, A_.size, C.size)
    for nom, m in (("clair neutre >190", (l > 190) & (s < 16)), ("gris 90-190 neutre", (l > 90) & (l <= 190) & (s < 16)), ("gris 45-90 neutre", (l > 45) & (l <= 90) & (s < 16)), ("sombre <=45", l <= 45), ("colore", s >= 16)):
        if m.sum() < 30: continue
        h = {}
        for g, b in zip(c[..., 1][m] // 6 * 6, c[..., 2][m] // 32 * 32): h[(g, b)] = h.get((g, b), 0) + 1
        print("  %-20s %5.2f %%  couleur mediane %s  rugosite/metal : %s" % (nom, m.mean() * 100, np.median(a[m], 0).astype(int), ", ".join("%d/%d %.0f%%" % (k[0], k[1], 100 * v / m.sum()) for k, v in sorted(h.items(), key=lambda z: -z[1])[:6])))
