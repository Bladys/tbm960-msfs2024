# -*- coding: utf-8 -*-
"""compose.py (Python de l'atelier) : occlusion x creux, marges debordees, trois PNG 4096 pour CKP_SIEGES dans sortie/texture. Option : essai (2048, dans travail/essai)."""
import os, sys, time
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, zoom
Z = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/"; T = Z + "travail/"; S = Z + "sortie/texture/"


def ecrit(A, nom): f = S + nom; os.makedirs(S, exist_ok=True); Image.fromarray(A).save(f + ".neuf", "PNG", compress_level=6); os.replace(f + ".neuf", f); print(nom, os.path.getsize(f) // 1024, "Ko", flush=True)


def tout():
    t0 = time.time(); ok = np.load(T + "peint_ok.npy"); i, j = distance_transform_edt(~ok, return_distances=False, return_indices=True).astype(np.int16)
    orm = np.load(T + "peint_orm.npy"); g = np.load(T + "peint_g.npy") > 0; ao = np.load(T + "ao.npy") if os.path.exists(T + "ao.npy") else np.full(g.shape, 255, np.uint8); a, b = distance_transform_edt(~g, return_distances=False, return_indices=True); big = ao[a, b].astype(np.float32) / 255; del a, b; big = np.clip(zoom(big, 2, order=1), 0, 1)
    # le jeu ajoute sa propre occlusion d'ecran : on garde un fond clair, sans creuser jusqu'au noir
    big = .08 + .92 * big ** .9; fin = orm[..., 0].astype(np.float32) / 255; orm[..., 0] = (np.clip(big * fin, .06, 1) * 255).round().astype(np.uint8); del big, fin; orm = orm[i, j]; ecrit(orm, "CKP_SIEGES_COMP.png"); del orm
    A = np.load(T + "peint_alb.npy")[i, j]; print("couleur : de", A.reshape(-1, 3).min(0), "a", A.reshape(-1, 3).max(0)); ecrit(A, "CKP_SIEGES_ALBD.png"); del A; N = np.load(T + "peint_nor.npy")[i, j]; ecrit(N, "CKP_SIEGES_NORM.png"); print("%.0f s" % (time.time() - t0))


if __name__ == "__main__": tout()
