# -*- coding: utf-8 -*-
"""Livree Raystudio N530VX : repose sur les nouvelles pales l'emblème rouge et le trait jaune, avec le dessin exact de livree_rs/outils/pales.py (lu, jamais ecrit).
python livree_pales.py <dossier texture neuf> <dossier de sortie> [modeles=<dossier des glTF neufs>] [apercu=<image.png>]
L'original exige une COMP de 4096 : la notre (2048) est agrandie, peinte, puis reduite. Ecrit TBM960_HELICE_ALBD.png et TBM960_HELICE_COMP.png a cote, puis les met en place d'un coup (jamais a travers un lien partage)."""
import os, sys
sys.dont_write_bytecode = True
RS = "H:/TBM 980/TBM 960/TBM projet tempo/livree_rs/outils"; sys.path.insert(0, RS)
import numpy as np
from PIL import Image
import avion as A, pales as P
Image.MAX_IMAGE_PIXELS = None
a_ = [x for x in sys.argv[1:] if "=" not in x]; O = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); E, S = a_; f = A.Lot.ajoute
if "modeles" in O: f.__defaults__ = tuple(O["modeles"] if d == A.MODELES else d for d in f.__defaults__)
a = np.array(Image.open(os.path.join(E, "TBM960_HELICE_ALBD.png")).convert("RGB")); c = np.array(Image.open(os.path.join(E, "TBM960_HELICE_COMP.png")).convert("RGB")); n = c.shape[0]; k = 4096 // n; assert a.shape[0] == 4096 and n * k == 4096, (a.shape, c.shape)
av = a.copy(); C4 = c.repeat(k, 0).repeat(k, 1) if k > 1 else c.copy(); P.peint(a, C4); c2 = C4.reshape(n, k, n, k, 3).astype(np.float32).mean((1, 3)).round().astype(np.uint8) if k > 1 else C4; os.makedirs(S, exist_ok=True)
for im, nom in ((a, "TBM960_HELICE_ALBD.png"), (c2, "TBM960_HELICE_COMP.png")): g = os.path.join(S, nom); Image.fromarray(im).save(g + ".neuf", "PNG", compress_level=6); os.replace(g + ".neuf", g)
d = (av != a).any(2); y, x = np.nonzero(d); print("livree : %d texels changes, colonnes %d a %d, lignes %d a %d ; ecrit dans %s" % (d.sum(), x.min(), x.max(), y.min(), y.max(), S))
if "apercu" in O: Image.fromarray(np.concatenate([a[:2400, :2200], C4[:2400, :2200]], 1)).resize((1650, 900), Image.LANCZOS).save(O["apercu"])
