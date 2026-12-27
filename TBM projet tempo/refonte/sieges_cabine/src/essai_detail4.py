# -*- coding: utf-8 -*-
"""Image de preuve : grain actuel, tuile 3 (sillons fins) et tuile 4 (sillons larges), toutes reduites comme le jeu le fera a 0,9 m ; cible a droite."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from essai_filtre import *
def tuile(nom, mm, n): a, c = (reduit(np.asarray(Image.open(O + "%s_%s.png" % (nom, q))), n) for q in ("NORM", "COMP")); return lambda s: dict(norm=a, comp=c, uvscale=4096 / 3.75 / mm, scale=1., masque=cuir)
c = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); b = (300, 300, 700, 520); g = lambda v: min(255, int(255 * (v / 255) ** .6))
for t, f in ((noir, "noir"), (None, "beige")):
    L = []
    for n, d in (("sans tuile (aujourd'hui)", None), ("tuile a sillons fins (0,3 mm)", tuile("detail_cuir3", 64., 3)), ("tuile a sillons larges (0,6 mm)", tuile("detail_cuir4", 128., 2))):
        im, _, _ = rend(S, K, 1247, 871, None, x2=2, teinte=t, force=.25 if t else .6, detail=d); print(f, n, {k: float(round(contraste(im, z), 1)) for k, z in Z.items()}); L.append((n, im.crop(b).point(g) if t else im.crop(b)))
    cote(L + ([("cible", c.crop((420, 330, 820, 550)).point(g))] if t else []), O + "essai_detail4_%s.png" % f, 330)
