# -*- coding: utf-8 -*-
"""Rendus de la zone trains, roues, helice, cales. Les fichiers provisoires du lanceur de rayons restent dans CE dossier."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
import scene
from scene import *
MOI = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/trains_helice/"
scene.ICI = MOI + "travail/"
EXCLUS = ("IMMAT", "GPU_CABLE", "CABLE_PP")
def net(S): return [s for s in S if not s["noeud"].startswith(EXCLUS)]
def cadre(S, motif):
    """boite des pieces dont le nom contient motif"""
    V = np.concatenate([s["V"].reshape(-1, 3) for s in S if motif in s["noeud"]]); return V.min(0), V.max(0)
def cote(a, b, fichier, h=800, titres=("NOUS", "REFERENCE")):
    """deux images cote a cote, meme hauteur, une barre de titre"""
    from PIL import ImageDraw, ImageFont
    ims = [Image.open(x).convert("RGB") if isinstance(x, str) else x.convert("RGB") for x in (a, b)]
    ims = [i.resize((max(1, round(i.size[0] * h / i.size[1])), h), Image.LANCZOS) for i in ims]
    L = sum(i.size[0] for i in ims) + 12; im = Image.new("RGB", (L, h + 34), (20, 20, 20)); d = ImageDraw.Draw(im); x = 0
    try: f = ImageFont.truetype("arial.ttf", 22)
    except Exception: f = None
    for i, t in zip(ims, titres): im.paste(i, (x, 34)); d.text((x + 8, 5), t, fill=(255, 255, 255), font=f); x += i.size[0] + 12
    im.save(fichier, quality=92); return im
