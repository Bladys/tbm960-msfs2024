# -*- coding: utf-8 -*-
"""Le rendu de pause_2412/retour_2512/scene.py avec le lanceur de rayons de src/vues.py : priorite normale (l'autre, en basse priorite, n'avance plus quand la machine est pleine), fichiers temporaires ici."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(os.path.join(ICI, "..", "..")); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(T, "refonte", "avion", "src"))
import numpy as np
import decoupe, gltf_np, plein_format, vues as VU                                # avant scene.py : son dossier a un autre decoupe.py
sys.path.insert(0, os.path.join(T, "pause_2412", "retour_2512"))
import scene as SC
TMP = os.path.join(ICI, "travail", "tmp_images")


def lance(tri, K, L, H, nom):
    os.makedirs(TMP, exist_ok=True); f = os.path.join(TMP, "camera_%d.cam" % os.getpid()); open(f, "wb").write(np.array([1], "<i4").tobytes() + K.astype("<f4").tobytes())
    try: z, _ = VU.lance("image", tri.reshape(-1, 3, 3), np.zeros(len(tri), np.uint8), f, "%dx%d" % (L, H), 6, 0, dossier=TMP)
    finally: os.remove(f)
    return np.frombuffer(z, "<f4").reshape(H, L, 4).copy()


SC.lance = lance
