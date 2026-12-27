# -*- coding: utf-8 -*-
"""Livree projetee de profil (a, y) : trois images couleur / rugosite-metal, pour les apercus sans depliage."""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decoration as DC
from decoration import couleur
pas = .07; a = np.arange(-60, -410, -pas); y = np.arange(112, -40, -pas); C_, R_, M_ = [], [], []
for i in range(0, len(y), 100):
    A, Y = np.meshgrid(a, y[i:i + 100]); X = np.stack([np.where((A < -273) & (Y > 31), 2.0, 20.0).ravel(), Y.ravel(), A.ravel()], 1).astype(np.float32); C, R, M = couleur(X, pas); n = A.shape; C_.append(C.reshape(*n, 3)); R_.append(R.reshape(n)); M_.append(M.reshape(n))
C, R, M = np.concatenate(C_), np.concatenate(R_), np.concatenate(M_); im = np.clip(C, 0, 1); im = np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055)
Image.fromarray((im * 255 + .5).astype(np.uint8)).save(sys.argv[1] + "/livree_c.png"); Image.fromarray((np.stack([np.ones_like(R), R, M], -1) * 255 + .5).astype(np.uint8)).save(sys.argv[1] + "/livree_orm.png"); print("livree", C.shape, a[0], a[-1], y[0], y[-1])
