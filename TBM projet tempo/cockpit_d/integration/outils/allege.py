# -*- coding: utf-8 -*-
"""allege.py : textures exterieures de 4096 ramenees a 2048 dans la copie, la ou la perte se voit le moins. Les originaux ne bougent pas ; les versions reduites sont gardees dans travail/reduites.
  COMP   metal, rugosite, ombre : toutes
  NORM   reliefs des pieces qui ne se voient que capot, soute ou trappes ouverts : moteur, alentour, soute, train
  ALBD   couleurs du groupe de parc, sauf ses inscriptions"""
import glob, os, re
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); REGLES = (r"TBM960_\w+_COMP\.png", r"TBM960_(MOTEUR|ALENTOUR|SOUTE|TRAIN)_NORM\.png", r"TBM960_GPU_(?!ETIQUETTES)\w+_ALBD\.png")


def applique(DST, OBJET, copie, taille=2048):
    """copie : celle de integre.py. Rend (nombre d'images, Mo gagnes en memoire)."""
    Image.MAX_IMAGE_PIXELS = None; n = g = 0
    for p in sorted(glob.glob("%s/%s/attachments/Rays/*/texture/*.png" % (DST, OBJET))):
        p = p.replace("\\", "/"); f = os.path.basename(p)
        if not any(re.fullmatch(r, f) for r in REGLES): continue
        with Image.open(p) as im:
            c = max(im.size)
            if c <= taille: continue
            r = os.path.dirname(ICI) + "/travail/reduites/" + f; os.makedirs(os.path.dirname(r), exist_ok=True)
            if not os.path.exists(r) or os.path.getmtime(r) < os.path.getmtime(p) or Image.open(r).size[0] != taille: im.resize((im.size[0] * taille // c, im.size[1] * taille // c), Image.BOX).save(r + ".neuf", "PNG", compress_level=6); os.replace(r + ".neuf", r)
        for d in ("texture/" + f, p[len(DST) + 1:]):
            if os.path.exists(DST + "/" + d): copie(r, d)
        n += 1; g += c * c * 4 / 3 * (1 if f.endswith("_NORM.png") else .5) * .75 / 1e6
    return n, g
