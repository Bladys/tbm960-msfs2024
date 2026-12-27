# -*- coding: utf-8 -*-
"""essai_rendu.py : siege gauche rendu sans Blender avec les cartes en travail (travail/peint_*.npy, sans l'occlusion generale). python essai_rendu.py vue... -> travail/pe_x_<vue>.jpg"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, peintre as PE
from scipy.ndimage import distance_transform_edt
V = dict(assise=((20.5, 6.5, -117.5), (13.6, -5.0, -131.5), 40), coin=((22.5, -1.5, -119.5), (17.6, -6.0, -127.5), 26), macro=((20.5, .5, -122), (18.6, -4.8, -128.5), 16), dossier=((17, 12, -118), (12.6, 6, -141), 40), entier=((27, 13, -98), (12.3, 4, -138), 40), oeil=((11.4, 25.2, -135), (13, -4, -128), 60), bas_dos=((14, 6, -124), (12.6, -1.5, -142), 38))
if __name__ == "__main__":
    ok = np.load(PE.T + "peint_ok.npy"); i, j = distance_transform_edt(~ok, return_distances=False, return_indices=True).astype(np.int16); C = [np.load(PE.T + "peint_%s.npy" % k)[i, j] for k in ("alb", "orm", "nor")]; vide = distance_transform_edt(~ok) > 12; C[0][vide], C[1][vide], C[2][vide] = 120, (255, 140, 0), (128, 128, 255); S = PE.scene((1,))
    for v in sys.argv[1:] or ["assise", "coin"]: PE.rendu(*V[v], nom="x_" + v, S=S, C=C, L=1100, H=1000, n_ombre=10)
