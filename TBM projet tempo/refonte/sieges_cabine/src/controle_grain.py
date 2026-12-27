# -*- coding: utf-8 -*-
"""Controle du grain mesure de la meme facon partout (pour la reception) : contraste local (ecart-type / moyenne, detail plus fin que 6 px) sur une zone unie de cuir ; aussi la taille du grain (longueur d'onde moyenne, px).
Usage : controle_grain.py image.png x0 y0 x1 y1 [facteur : px de l'image pour 1 px de la cible]"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
f = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2:6]); a = np.asarray(Image.open(f).convert("RGB")).astype(float) / 255; G = a @ np.array((.2126, .7152, .0722)); H = G - nd.gaussian_filter(G, 6); h = H[y0:y1, x0:x1]; g = G[y0:y1, x0:x1]
w = np.hanning(h.shape[0])[:, None] * np.hanning(h.shape[1])[None]; P = np.abs(np.fft.fft2((h - h.mean()) * w)) ** 2; fy, fx = np.meshgrid(np.fft.fftfreq(h.shape[0]), np.fft.fftfreq(h.shape[1]), indexing="ij"); r = np.hypot(fy, fx); print("%s : contraste %.1f %%, onde moyenne %.1f px" % (f.split("/")[-1], 100 * h.std() / g.mean(), 1 / ((P * r).sum() / P.sum())))
