# -*- coding: utf-8 -*-
"""lisse_ao.py <brut.npz : ao, plein> <sortie.png> : retire le grain de calcul d'une carte d'occlusion, ilot par ilot (deux ilots voisins ne se melangent jamais, le fond n'entre pas dans la moyenne). Appele par cuire_fus.py.
Lissage gaussien normalise de 1,4 pixel a 4096 (3 mm environ) ; la ou l'ombre change vite (bord franc, fente), la valeur cuite est gardee pour l'essentiel : les contacts restent nets."""
import sys, time
import numpy as np
from PIL import Image
from scipy import ndimage as ND


def lisse(a, m, s, seuil=.10):
    """a : carte ; m : pixels couverts ; s : ecart type en pixels ; seuil : ecart au-dela duquel le relief de l'ombre l'emporte sur le grain."""
    l, n = ND.label(m, np.ones((3, 3))); r = a.copy(); b = int(4 * s) + 2
    for i, q in enumerate(ND.find_objects(l), 1):
        q = tuple(slice(max(0, x.start - b), x.stop + b) for x in q); k = (l[q] == i).astype(np.float32); G = lambda x, s: ND.gaussian_filter(x * k, s, mode="constant") / np.maximum(ND.gaussian_filter(k, s, mode="constant"), 1e-6)
        v = G(a[q], s); pente = np.abs(G(a[q], .7 * s) - G(a[q], 2 * s)); w = np.clip((pente - .4 * seuil) / (.6 * seuil), 0, 1); r[q] = np.where(k > 0, v * (1 - .7 * w) + a[q] * .7 * w, r[q])
    return r, n


if __name__ == "__main__":
    t = time.time(); d = np.load(sys.argv[1]); a, m = d["ao"].astype(np.float32), d["plein"]; r, n = lisse(a, m, max(.7, 1.4 * a.shape[0] / 4096)); r[~m] = 1; x = (np.clip(r, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(np.dstack([x] * 3)).save(sys.argv[2], compress_level=4); print("  occlusion lissee : %d ilots, %.1f %% de l'image, ecart moyen %.2f sur 255, %.0f s" % (n, 100 * m.mean(), 255 * np.abs(r - a)[m].mean(), time.time() - t))
