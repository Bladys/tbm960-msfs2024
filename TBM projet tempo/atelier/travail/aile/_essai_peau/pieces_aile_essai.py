# -*- coding: utf-8 -*-
"""essai de l'atelier : une tole de l'aile avec l'ouverture du train et les trappes rondes, sur la carte PEAU"""
import numpy as np
import cotes_aile as G, tolerie as T
from cotes_aile import PEAU, uv, ligne, bord_plan, bord_ligne


def pieces():
    L = []; e = .03
    # intrados, un seul panneau : bord arriere du boudin -> bord de la peau fixe, emplanture -> x 110
    av = bord_ligne(lambda x: G.BOUDIN_B(x) + .25, "b", 29.62, 110.3); ar = bord_ligne(G.LEVRE_B, "b", 110.3, 29.62); C = np.concatenate([av, ar]); tr = [ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b")[:-1]]
    for x, a, d in G.TRAPPES_RONDES:
        if x + 5 < 110: t = np.linspace(0, 2 * np.pi, 40, endpoint=False); r = d / 25.4 / 2 + .02; tr.append(uv(np.full(40, x), np.full(40, a), "b") + r * np.stack([np.cos(t), np.sin(t)], 1))
    L.append(dict(p=T.tole("AILE_ESSAI_BAS", PEAU, C, tr, d0=-.05, maille=(6.0, 2.0), bord=(3.0, 1.0), dos=False), nom="AILE_ESSAI_BAS", os_="AILE", libelle="essai", ref="[E]", eclate=(0, -5, 0), atlas="W", ouvert=1))
    # extrados jusqu'a la levre, avec epaisseur
    av = bord_ligne(lambda x: G.BOUDIN_H(x) + .25, "h", 29.62, 110.3); ar = bord_ligne(G.LEVRE, "h", 110.3, 29.62); C = np.concatenate([av, ar])
    L.append(dict(p=T.tole("AILE_ESSAI_HAUT", PEAU, C, d0=-float(G.EP_LEVRE), maille=(6.0, 2.0), bord=(3.0, 1.0)), nom="AILE_ESSAI_HAUT", os_="AILE", libelle="essai", ref="[E]", eclate=(0, 5, 0), atlas="W"))
    return L
