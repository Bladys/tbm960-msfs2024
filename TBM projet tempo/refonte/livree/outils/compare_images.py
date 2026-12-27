# -*- coding: utf-8 -*-
"""Compare la livree de sortie/ a une livree deja posee, image par image : texels differents DANS les ilots des modeles actuels (visibles) et dans les marges ; pour les premiers, quels noeuds. Lecture seule.
compare_images.py [dossier de textures] [planche ...]      par defaut projet/texture.RAYSTUDIO_N530VX"""
import hashlib, os, sys
import numpy as np
from PIL import Image
import avion as A, rendu as R, uvmap as U
Image.MAX_IMAGE_PIXELS = None
q = sys.argv[1:]; D = q.pop(0) if q and os.path.isdir(q[0]) else A.TEXTURES + ".RAYSTUDIO_N530VX"; h = lambda f: hashlib.md5(open(f, "rb").read()).hexdigest()
a = {f for f in os.listdir(D) if f.endswith((".png", ".xml")) and "APERCU" not in f}; b = {f for f in os.listdir(R.SORTIE) if f.endswith((".png", ".xml"))}; print("avant", len(a), "fichiers, apres", len(b), "; disparus :", sorted(a - b), "; nouveaux :", sorted(b - a)); pareil = 0
for f in sorted(a & b):
    if q and not any(k in f for k in q): continue
    if h(D + "/" + f) == h(R.SORTIE + "/" + f): pareil += 1; continue
    if not f.endswith(".png"): print("  fiche changee", f); continue
    A.attends(1.2, f); x, y = Image.open(D + "/" + f), Image.open(R.SORTIE + "/" + f)
    if x.size != y.size or x.mode != y.mode: print("  %-36s taille ou mode change : %s %s -> %s %s" % (f, x.size, x.mode, y.size, y.mode)); continue
    x, y = np.asarray(x), np.asarray(y); n = x.shape[0]; e = np.abs(x.astype(np.int16) - y).reshape(n, n, -1).max(2); alb = f.rsplit("_", 1)[0] + "_ALBD.png"
    if not e.any(): pareil += 1; continue
    L = A.complet(sans=(), garde=lambda m, k, ma, al: al == alb); C = U.remplit(L.UV, n); I = C >= 0; d = e > 2; print("  %-36s texels differents (> 2) : %7d dans les ilots (%.4f %%, ecart maximal %d), %7d hors des ilots" % (f, (d & I).sum(), 100 * (d & I).sum() / I.sum(), e[I].max(), (d & ~I).sum()), flush=True)
    if (d & I).any():
        t = C[d & I]; g = L.g[t]
        for i, k in sorted(zip(*np.unique(g, return_counts=True)), key=lambda v: -v[1])[:8]:
            c = L.P[t[g == i]].mean(1); print("        %-28s %7d texels   x %.0f..%.0f  y %.0f..%.0f  a %.0f..%.0f" % (L.groupes[i]["noeud"], k, *[w(c[:, j]) for j in range(3) for w in (np.min, np.max)]), flush=True)
print(pareil, "fichiers identiques")
