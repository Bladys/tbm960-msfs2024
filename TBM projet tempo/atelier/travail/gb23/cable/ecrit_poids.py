# -*- coding: utf-8 -*-
"""Ajoute au npz l'abscisse d'os (rang de l'os + poids du suivant) voulue pour chaque anneau : celle qui a servi a ajuster les os (ajuste.poids_anneau). Le reste du npz est garde tel quel."""
from ajuste import *
Z_ = dict(np.load(FD_NPZ)); s, u, j, w = anneaux(Z_["s_os"], 13, 3, 3, True); print("anneaux", len(s), "memes abscisses que le npz :", np.abs(s - Z_["s_anneaux"]).max())
assert np.abs(s - Z_["s_anneaux"]).max() < 1e-4
Z_["os_anneaux"] = (j + w).astype(float); np.savez_compressed(FD_NPZ, **Z_); print("rang + poids :", np.round(j + w, 3).tolist())
