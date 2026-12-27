# -*- coding: utf-8 -*-
"""Essai des inscriptions en relief sur des cartes deja cuites, sans Blender : python essai_grave.py <dossier de travail> <sortie.png>"""
import sys, os, time
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src"; sys.path.insert(0, S); sys.dont_write_bytecode = True
import numpy as np
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
import cotes_train as K, peindre_moteur as PM, pieces_train_lettres as PL
from peindre_moteur import lis, lineaire, normale
from PIL import Image
T, sortie = sys.argv[1], sys.argv[2]; PM.T = T; nom = "roue"; ORDRE = open(os.path.join(T, "finitions_ordre.txt"), encoding="utf-8").read().split("\n")
c, orm, nor = lineaire(lis(nom + "_couleur")), lis(nom + "_orm"), normale(nom); num = np.round((np.asarray(Image.open(os.path.join(T, nom + "_finition.png")).convert("RGB"))[..., 0].astype(np.float32) - .5) / 2).astype(int) - 1
p = np.load(os.path.join(T, nom + "_position.npy"))[::-1]; vide = p.min(2) < -99; P = np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1); print("position", p.shape, p[~vide].min(0), p[~vide].max(0), "finitions", [(ORDRE[i], int((num == i).sum())) for i in np.unique(num) if i >= 0])
av = nor.copy(); t = time.time(); r = PL.grave(P, num, ORDRE, nor, c, orm, K, vide); print("relief %d px, rouge %d px, %.1f s" % (*r, time.time() - t)); d = np.abs(nor - av).max(2); print("ecart max", d.max(), "pixels changes", (d > .004).sum())
# lumiere rasante, chaque pixel remis dans son orientation reelle n'est pas utile ici : on montre la carte
v = nor * 2 - 1; g = np.clip(.5 + .5 * (-.6 * v[..., 0] - .6 * v[..., 1]), 0, 1); im = np.concatenate([np.clip(nor, 0, 1), np.repeat(g[..., None], 3, 2)], 1); Image.fromarray((im * 255).astype(np.uint8)).save(sortie); print(sortie, im.shape)
