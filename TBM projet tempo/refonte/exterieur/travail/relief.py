"""relief.py : part des pixels qui portent vraiment du relief dans chaque carte, et contraste des autres cartes"""
import os, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/texture/"; tot = 0
for n in ("FUSELAGE_AV", "FUSELAGE_AR", "EMPENNAGE", "OUVRANTS", "CAPOT", "AILE", "VOILURE", "MECANISME_AILE", "CABINE", "MOTEUR", "TRAIN"):
    s = []
    for m in ("ALBD", "COMP", "NORM"):
        f = B + "TBM960_%s_%s.png" % (n, m); im = Image.open(f); s.append("%s %d" % (m, im.size[0])); tot += im.size[0] * im.size[1] * 4 / 3
        if m == "NORM": a = np.asarray(im.convert("RGB"))[..., :2].astype(int) - 128; e = np.hypot(a[..., 0], a[..., 1]) / 127.; rel = (e > .035).mean() * 100, (e > .12).mean() * 100
    print("%-16s %s | relief sensible sur %4.1f %% de la carte, fort sur %4.1f %%" % (n, " ".join(s), *rel), flush=True)
a = np.asarray(Image.open(B + "CKP_SIEGES_NORM.png").convert("RGB"))[..., :2].astype(int) - 128; e = np.hypot(a[..., 0], a[..., 1]) / 127.; print("sieges du poste (cible)", round((e > .035).mean() * 100, 1), round((e > .12).mean() * 100, 1)); print("memoire de ces onze jeux : %.0f Mo" % (tot / 1e6))
