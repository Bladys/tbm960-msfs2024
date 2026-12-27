"""brillance des faces peintes : textures d'origine (blanc) contre livree Raystudio, au milieu des triangles exterieurs des deux portes avant et des portes principales"""
import os, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from pbr import *
P0 = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/"
S = charge_pbr(["CAPOT", "FUSELAGE", "TRAIN", "AILE_GAUCHE", "TRAIN_GAUCHE"], dict(TRAIN=dict(TRAIN_AVANT=0.), TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=6.6667))); print(sorted(S[0].keys()))
for d in ("texture", "texture.RAYSTUDIO_N530VX"):
    for n in ("SOUTE", "VOILURE", "CAPOT", "FUSELAGE_AV", "AILE"):
        f = P0 + d + "/TBM960_%s_COMP.png" % n; g = P0 + d + "/TBM960_%s_ALBD.png" % n
        if not os.path.exists(f): print(d, n, "absente"); continue
        c = np.asarray(Image.open(f).convert("RGB").resize((1024, 1024), Image.NEAREST)); a = np.asarray(Image.open(g).convert("RGB").resize((1024, 1024), Image.NEAREST)) if os.path.exists(g) else None
        v = c[..., 1] / 255.; m = c[..., 2] < 60; noir = m & (a.max(2) < 45) & (a.max(2) > 20); blanc = m & (a.min(2) > 180); print("%-26s %-12s peinture noire %5.1f %% rugosite mediane %.2f | peinture blanche %5.1f %% rugosite %.2f" % (d, n, 100 * noir.mean(), np.median(v[noir]) if noir.any() else -1, 100 * blanc.mean(), np.median(v[blanc]) if blanc.any() else -1))
