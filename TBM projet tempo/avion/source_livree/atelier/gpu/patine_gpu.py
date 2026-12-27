# -*- coding: utf-8 -*-
"""Patine du groupe de parc : un matériel neuf, en service depuis quelques semaines sur un parking propre. Outils et repère : patine.py ; F.P est en pouces dans le repère du chariot (y = hauteur au-dessus du sol, a vers l'avant).
La planche A montre une machine propre : poussière légère sur le dessus, bas de caisse et pneus un peu poussiéreux, quelques éclats aux pare-chocs, traces de doigts autour des commandes. Rien de rouillé."""
import numpy as np
from patine import *

POUSSIERE, TERRE, NOIR = (.330, .300, .250), (.200, .170, .130), (.030, .028, .026)


def _bas(F, haut=20.0, large=9.0): return marche(F.P[..., 1], haut, haut - large)      # 1 près du sol, 0 en haut


def _peintures(F):
    p = F.est("gpu_blanc"); voile(F, p, .014, 8.0, 301); poussiere(F, p, .040, POUSSIERE, 302, 6.0); creux(F, p, .20, (.070, .062, .052), .55, 303, .7); eclats(F, p, .006, (.010, .028), None, 304, (((.20, .20, .20), .6), ((.42, .41, .39), .4)))
    c = F.est("gpu_chassis", "gpu_jante", "gpu_arceau", "gpu_grille"); voile(F, c, .030, 4.0, 311); poussiere(F, c, .16, POUSSIERE, 312, 2.6); creux(F, c, .26, (.060, .052, .042), .50, 313, 1.0)
    k = c * _bas(F) * np.clip(.10 + .45 * br(F, c, (2.2, 1.1, 2.2), 4, 314), 0, 1); F.teinte(k * .34, TERRE, .74)      # projections des roues sur le bas du châssis et les jantes
    eclats(F, F.est("gpu_chassis") & (np.abs(F.N[..., 1]) < .7), .035, (.010, .034), .15 + _bas(F, 26, 10), 315, (((.150, .150, .152), .7), ((.330, .330, .330), .3)))
    a = F.est("gpu_arceau"); k = a * marche(F.P[..., 1], 50.0, 58.0) * np.clip(.35 + .5 * br(F, a, (3.0, 1.2, 1.2), 3, 316), 0, 1); F.orm[..., 1] = np.where(a, np.clip(F.orm[..., 1] - .12 * k, .18, 1), F.orm[..., 1])      # barre de poussée lustrée par les mains
    r = F.est("gpu_rouge", "gpu_jaune"); voile(F, r, .025, 2.0, 317); creux(F, r, .22, (.060, .045, .035), .55, 318, .5)


def _pneus(F):
    p = F.est("pneu", "pneu_use"); voile(F, p, .05, 1.8, 321); k = p * np.clip(.30 + .40 * br(F, p, (1.0, 1.0, 1.0), 4, 322), 0, 1); F.teinte(k * .26, (.150, .132, .106), .88); creux(F, p, .30, (.120, .104, .082), .62, 323, .8)      # poussière claire dans les rainures et sur les flancs
    for a in (-303 / 25.4, -1703 / 25.4): foyer(F, F.est("gpu_moyeu", "visserie"), (0, 11.0, a), 5.0, .16, (.080, .050, .026), .42, .0, 324, axe=(1, 0, 0))


def _metaux(F, k=1.0):
    for f in ("acier_nu", "acier_phosphate", "cadmium_jaune", "visserie", "bronze", "gpu_moyeu", "gpu_transfo"): creux(F, F.est(f), .34 * k, (.080, .055, .034), .66, 331, .4)
    m = F.est("alu_brut", "alu_brosse", "inox", "inox_poli", "gpu_tole_int", "plaque_alu"); voile(F, m, .045, 1.6, 332); creux(F, m, .26 * k, (.090, .084, .074), .60, 333, .6); poussiere(F, m, .10, POUSSIERE, 334, 2.0)
    b = F.est("gpu_barre", "cuivre", "gpu_bobinage"); voile(F, b, .09, .9, 335); creux(F, b, .30 * k, (.090, .046, .022), .62, 336, .5)
    n = F.est("caoutchouc_noir", "joint_caoutchouc", "plastique_noir", "gaine_noire", "gpu_fond", "gpu_isolant", "gpu_carte", "cable_blanc"); voile(F, n, .03, 1.6, 337); poussiere(F, n, .12, POUSSIERE, 338, 1.6)


def _cables(F):
    g = F.est("gpu_gaine", "gpu_traceur"); voile(F, g, .05, 1.2, 341); k = g * np.clip(-.05 + .45 * br(F, g, (1.6, 1.0, 1.6), 4, 342), 0, 1); F.teinte(k * .24, (.120, .106, .086), .86)      # la gaine traîne par terre : poussière grise, plus forte par endroits


def ATLAS_P(F): _peintures(F); _metaux(F)


def ATLAS_N(F): _peintures(F); _pneus(F); _metaux(F, 1.2)


def ATLAS_U(F):
    _peintures(F); _metaux(F, .8); _cables(F)
    import cotes_gpu as G
    p = F.est("gpu_chassis", "gpu_grille", "gpu_fond", "plastique_noir", "noir_brillant")
    for q in (G.ARRET, G.MARCHE, G.ARRET_BP, G.SELECTEUR):                          # traces de doigts autour des commandes : plus lisses, à peine plus claires
        c = G.pt(*{"s": 18.0 + 196.0 * (q["h"] - 1032.0) / 448.0, "h": q["h"], "lat": q["lat"]}.values()); d = np.linalg.norm(F.P - np.asarray(c, np.float32), axis=-1) / 2.2; m = p & (d < 2)
        if m.any(): k = np.where(m, np.exp(-d * d * 1.4) * np.clip(.4 + .5 * br(F, m, (.5, .5, .5), 4, 351), 0, 1), 0); F.orm[..., 1] = np.clip(F.orm[..., 1] - .13 * k, .08, 1); F.teinte(k * .05, (.10, .09, .08))
