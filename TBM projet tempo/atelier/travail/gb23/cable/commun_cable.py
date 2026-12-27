# -*- coding: utf-8 -*-
"""Chemins et outils communs aux essais du module cable (numpy ; jamais lu par l'atelier)."""
import os, sys, pickle
import numpy as np
A = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; T = A + "travail/gb23/cable/"
os.environ.setdefault("FAMILLE", "gb23"); sys.path[:0] = [A + "gb23", A + "commun"]
import cotes_gb23 as G
Z = np.asarray(G.Z_PRISE); X = np.array([.08606421, .60046784, .79500398]); X = X - (X @ Z) * Z; X /= np.linalg.norm(X); R_PRISE = np.stack([X, np.cross(Z, X), Z], 1); ENFONCEE = -1.60
def prise_locale(noms=("CTX_GPU_PRISE",)):
    D = pickle.load(open(T + "avion.pkl", "rb")); O = G.PRISE + ENFONCEE * Z; return {n: ((D[n][0] - O) @ R_PRISE, D[n][1]) for n in noms}
