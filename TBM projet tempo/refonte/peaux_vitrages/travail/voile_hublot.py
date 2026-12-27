# -*- coding: utf-8 -*-
"""Image de verre de hublot proposee : 1024 pixels pour un metre (verres_uv.py met les verres a cette echelle), teinte unie et voile de poussiere a peine visible, qui se repete sans couture.
python voile_hublot.py <sortie.png> [taille=1024] [force=1]"""
import sys, numpy as np
from PIL import Image
O = dict(a.split("=") for a in sys.argv[2:]); n = int(O.get("taille", 1024)); k = float(O.get("force", 1)); r = np.random.default_rng(960)


def bruit(lx, ly=None):          # bruit gaussien periodique, longueurs en millimetres
    ly = ly or lx; f = np.fft.fft2(r.standard_normal((n, n))); fx, fy = np.fft.fftfreq(n)[None], np.fft.fftfreq(n)[:, None]; g = np.fft.ifft2(f * np.exp(-2 * (np.pi * fx * lx * n / 1024) ** 2 - 2 * (np.pi * fy * ly * n / 1024) ** 2)).real; return g / g.std()


voile = np.clip(.5 + .25 * bruit(60) + .20 * bruit(9), 0, 1); grain = np.clip(bruit(.75) - 2.25, 0, 1.2) / 1.2 * np.clip(.4 + .5 * bruit(40), 0, 1.2)      # nappe tres douce ; grains de poussiere de 1 mm, clairsemes et groupes
coulure = np.clip(bruit(1.6, 38) - 1.6, 0, 1) * np.clip(bruit(50) * .5 + .2, 0, 1)                                                                             # traces de seche, en hauteur
a = np.clip(voile * .055 + grain * .30 + coulure * .10, 0, .4) * k; base, poussiere = np.array([float(x) for x in O.get("teinte", "40,46,56").split(",")]), np.array([150, 148, 140.]); c = base + (poussiere - base) * a[..., None]; al0 = float(O.get("alpha", 90)); al = al0 + (255 - al0) * a * .55
im = np.dstack([c, al]); Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8), "RGBA").save(sys.argv[1]); print("teinte moyenne", im.reshape(-1, 4).mean(0).round(1), "alpha max", im[..., 3].max().round(0))
