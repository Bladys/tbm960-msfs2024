# -*- coding: utf-8 -*-
"""Textures finales MSFS 2024 du train avant, a partir des cartes cuites par cuire_train.py.
python peindre_train.py <dossier de travail> <dossier texture> [lettres TSR]      (numpy, pillow, scipy)

Jeux : TBM960_TRAIN (jambe et mecanisme), TBM960_SOUTE (puits, trappes, attaches), TBM960_ROUE.
La peau du ventre et des trappes est noir brillant dans la livree du demonstrateur ; la variante texture.BLANC_NEUTRE la rend blanche, comme le capot.
La bande du haut de TBM960_ROUE est reservee a la roue floue : exporter_train.py y ecrit la moyenne des couleurs sur un tour."""
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import peindre_moteur as PM
from peindre_moteur import srgb, lineaire, bruit, lis, comble, ecris, normale, comp, PEINTURE
from PIL import Image

T, SORTIE = sys.argv[1], sys.argv[2]; LETTRES = sys.argv[3] if len(sys.argv) > 3 else "TSR"; PM.T, PM.SORTIE = T, SORTIE
BLANC = os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".BLANC_NEUTRE")
JEUX = dict(T=("train", "TBM960_TRAIN"), S=("soute", "TBM960_SOUTE"), R=("roue", "TBM960_ROUE"))
ORDRE = open(os.path.join(T, "finitions_ordre.txt"), encoding="utf-8").read().split("\n")


def numeros(nom):
    """Numero de finition de chaque pixel (rang dans finitions_ordre.txt), -1 ailleurs."""
    return np.round((np.asarray(Image.open(os.path.join(T, nom + "_finition.png")).convert("RGB"))[..., 0].astype(np.float32) - .5) / 2).astype(int) - 1


for L in LETTRES:
    nom, sortie = JEUX[L]; print("jeu", L, flush=True)
    if not os.path.exists(os.path.join(T, nom + "_couleur.png")):
        print("   absent"); continue
    fond = comble(nom); c, orm, ao, nor = lineaire(lis(nom + "_couleur")), lis(nom + "_orm"), lis(nom + "_ao", "L"), normale(nom); num = numeros(nom); est = lambda f: num == ORDRE.index(f); n = c.shape[0]
    peau = est("ventre_noir")
    if peau.any():                                    # peau peinte : meme noir que le bas du capot, sans crasse ni usure d'arete marquee
        g = bruit(n, n, 300, 300, 4, 1); col, r, me = PEINTURE["noir"]; c[peau] = (np.array(col, np.float32) * (1 + .004 * g)[..., None])[peau]; orm[..., 1] = np.where(peau, r + .004 * g, orm[..., 1]); orm[..., 2] = np.where(peau, me, orm[..., 2])
    ecris(srgb(c), sortie, "ALBD", SORTIE, fond); ecris(comp(ao, orm), sortie, "COMP", SORTIE, fond); ecris(nor, sortie, "NORM", SORTIE, fond if L == "S" else None)
    if peau.any():
        col, r, me = PEINTURE["blanc"]; c[peau] = (np.array(col, np.float32) * (1 + .004 * g)[..., None])[peau]; orm[..., 1] = np.where(peau, r + .004 * g, orm[..., 1]); ecris(srgb(c), sortie, "ALBD", BLANC, fond); ecris(comp(ao, orm), sortie, "COMP", BLANC, fond)
print("peinture terminee")
