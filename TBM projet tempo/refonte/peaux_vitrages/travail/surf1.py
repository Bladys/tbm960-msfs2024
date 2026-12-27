# -*- coding: utf-8 -*-
"""surf1.py : la surface de reference S est-elle lisse ? zebre analytique (sans maillage) du flanc gauche, vue de cote et de trois quarts, et carte de la variation de courbure."""
import sys, os, time, numpy as np
sys.dont_write_bytecode = True
SF = sys.argv[1]; SORT = sys.argv[2]; sys.path[:0] = [SF, os.path.dirname(SF)]
import surface_fuselage as S
from PIL import Image
t0 = time.time()
z = np.load(os.path.join(SF, "verriere.npz")); print("verriere", {k: (z[k].shape, float(np.min(z[k])), float(np.max(z[k]))) for k in z.files})
c = np.load(os.path.join(SF, "raccord.npz")); print("raccord", {k: (c[k].shape, float(np.min(c[k])), float(np.max(c[k]))) for k in c.files})
th = np.radians(np.arange(0, 180.01, .25)); a = np.arange(-73.4, -364, -.25); TH, A = np.meshgrid(th, a, indexing="ij")
P = S.point(TH, A); N = S.normale(TH, A); print("grille", P.shape, "%.1f s" % (time.time() - t0)); np.savez(os.path.join(SORT, "surf_S.npz"), th=th, a=a, P=P.astype(np.float32), N=N.astype(np.float32))
