# -*- coding: utf-8 -*-
"""Triangles de l'export du jour, dans le repère du poste : essai/triangles.npz (T : n x 3 x 3 mètres ; N : nom du nœud). Lu par ecrit_eclairage.py, qui vérifie chaque faisceau.

    python outils/fait_triangles.py"""
import os, sys
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/"; sys.path[:0] = [ICI, ICI + "outils"]
import genere
from voit_ouvert import Gltf
d = genere.export_du_jour() + "/model/"; T, N = Gltf(d).triangles(); f = ICI + "essai/triangles"; np.savez_compressed(f + "_neuf.npz", T=T, N=N); os.replace(f + "_neuf.npz", f + ".npz"); print(d, len(T), "triangles")
