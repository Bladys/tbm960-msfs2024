# -*- coding: utf-8 -*-
"""Couleurs exactes du dossier de l'utilisateur : fonds PBR, rouge des bandes, blanc et rouge du logo, jaune des pales."""
import glob, os
import numpy as np
from PIL import Image
import avion as A
Image.MAX_IMAGE_PIXELS = None; D = A.ANCIEN + "/archive/Raystudio-TBM960-Black-Edition/"
for f in sorted(glob.glob(D + "04_Materiaux_PBR/*")):
    if f.lower().endswith("png"): i = Image.open(f); x = np.asarray(i.convert("RGB").resize((256, 256), Image.BOX)); print(os.path.basename(f), i.size, i.mode, "moyenne", x.reshape(-1, 3).mean(0).round(1), "min", x.reshape(-1, 3).min(0), "max", x.reshape(-1, 3).max(0))


def zone(f, b, filtre):
    x = np.asarray(Image.open(D + f).convert("RGB").crop(b)).reshape(-1, 3).astype(int); m = filtre(x); print(os.path.basename(f), b, m.sum(), "pixels ; mediane", np.median(x[m], 0), "quartiles", np.percentile(x[m], 25, 0), np.percentile(x[m], 75, 0))


rouge = lambda x: (x[:, 0] > 150) & (x[:, 0] > 3 * x[:, 1]) & (x[:, 0] > 3 * x[:, 2]); blanc = lambda x: x.min(1) > 200; jaune = lambda x: (x[:, 0] > 190) & (x[:, 1] > 150) & (x[:, 2] < 90)
zone("01_Vues_4K/01_Gauche.png", (1300, 1100, 2700, 1290), rouge); zone("01_Vues_4K/02_Droite.png", (1100, 1100, 2700, 1290), rouge); zone("02_Textures_4K/05_Derive_gauche.png", (1450, 1700, 3250, 2950), rouge); zone("02_Textures_4K/05_Derive_gauche.png", (1450, 1700, 3250, 2950), blanc); zone("02_Textures_4K/05_Derive_gauche.png", (1250, 3080, 3080, 3620), blanc); zone("02_Textures_4K/01_Fuselage_gauche.png", (700, 2300, 3300, 2560), rouge); zone("02_Textures_4K/12_Pales.png", (1750, 1300, 2400, 2700), rouge); zone("02_Textures_4K/12_Pales.png", (1750, 1300, 2400, 2700), blanc); zone("02_Textures_4K/12_Pales.png", (3300, 1200, 3700, 3000), jaune)
for f in ("02_Textures_4K/01_Fuselage_gauche.png", "02_Textures_4K/05_Derive_gauche.png", "02_Textures_4K/12_Pales.png"):
    x = np.asarray(Image.open(D + f).convert("RGB").resize((512, 512), Image.BOX)).reshape(-1, 3); v, n = np.unique(x // 4 * 4, axis=0, return_counts=True); print(f, "teintes les plus frequentes", [(tuple(int(q) for q in v[i]), int(n[i])) for i in np.argsort(-n)[:4]])
