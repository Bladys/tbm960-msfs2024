# -*- coding: utf-8 -*-
"""Patine du groupe de parc Guinault GB2/3 : un matériel récent, entretenu, qui a quelques mois de parking. Outils et repère : patine.py ; F.P est en pouces dans le repère du chariot (y = hauteur au-dessus du sol, a vers l'avant).
Ce qui se voit : poussière légère sur le dessus, bas du châssis et roues un peu poussiéreux, crasse fine dans les angles, frottement du câble dans le grand bac, traces de doigts autour des commandes, gras aux articulations, noir de fumée sous l'échappement. Rien de rouillé, presque pas d'éclats."""
import numpy as np
import cotes_gb23 as G
from patine import *
from relief_pneus import relief_pneus

MM = 1 / 25.4; POUSSIERE, TERRE, GRAS, SUIE = (.330, .300, .250), (.200, .170, .130), (.055, .042, .028), (.012, .011, .010)
JAUNES, NOIRS, PLASTIQUES = ("gb_jaune",), ("gb_noir", "gb_sombre", "noir_satin", "anodise_noir", "noir_mat"), ("caoutchouc_noir", "joint_caoutchouc", "plastique_noir", "interieur_noir", "cable_blanc", "teflon", "tuyau_annele")


def _bas(F, haut=9.0, large=6.5): return marche(F.P[..., 1], haut, haut - large)      # 1 près du sol, 0 en haut
def _pres(F, x, h, a, r): return np.linalg.norm(F.P - np.asarray((x * MM, h * MM, a * MM), np.float32), axis=-1) / (r * MM)      # distance au point (mm), rapportée au rayon


def _roues(F):
    """part de chaque pixel dans le champ des projections : près du sol, autour des trois roues"""
    k = np.zeros(F.P.shape[:-1], np.float32)
    for x, a, r in ((G.ROUE_AR["x"], G.ROUE_AR["a"], 330.0), (-G.ROUE_AR["x"], G.ROUE_AR["a"], 330.0), (0.0, G.ROUE_AV["a"], 240.0)): k = np.maximum(k, marche(_pres(F, x, 60.0, a, r), 1.0, .30))
    return k


def _peintures(F):
    p = F.est(*JAUNES); voile(F, p, .014, 7.0, 401); poussiere(F, p, .030, POUSSIERE, 402, 5.0); creux(F, p, .24, (.110, .070, .022), .55, 403, .6); eclats(F, p, .005, (.008, .022), .3 + _bas(F), 404, (((.20, .20, .20), .6), ((.42, .41, .39), .4)))
    k = p * np.maximum(.55 * _bas(F), _roues(F)) * np.clip(.05 + .45 * br(F, p, (1.6, .9, 1.6), 4, 405), 0, 1); F.teinte(k * .26, TERRE, .66)      # projections des roues sur le cadre
    i = F.est("gb_jaune_int"); voile(F, i, .030, 4.0, 406); poussiere(F, i, .10, POUSSIERE, 407, 2.6); creux(F, i, .34, (.090, .062, .026), .56, 408, .8)
    bac = i & (F.P[..., 2] < G.BAC["a"][1] * MM) & (F.P[..., 1] > 470 * MM)      # le câble enroulé frotte les parois du grand bac : voile noir de caoutchouc et fines rayures, dans le sens des boucles
    k = bac * marche(F.P[..., 1], 800 * MM, 640 * MM) * np.clip(-.10 + .42 * br(F, bac, (3.2, .55, 3.2), 4, 409), 0, 1); F.teinte(k * .16, (.060, .052, .036), .52); rayures(F, bac, 150, (.4, 2.2), (.62, .42, .10), .50, 0, 410, None, .28)
    c = F.est(*NOIRS); voile(F, c, .011, 2.2, 411); poussiere(F, c, .065, POUSSIERE, 412, 1.1); creux(F, c, .24, (.060, .052, .042), .50, 413, .8)
    g = F.est("gb_gris"); voile(F, g, .030, 3.0, 414); poussiere(F, g, .14, POUSSIERE, 415, 2.4); creux(F, g, .34, (.090, .078, .060), .58, 416, .8)
    b = F.est("gb_bleu"); voile(F, b, .024, 3.0, 417); poussiere(F, b, .085, POUSSIERE, 418, 2.6); creux(F, b, .26, (.050, .046, .044), .55, 419, .7); rayures(F, b, 26, (.2, 1.1), (.050, .110, .300), .46, 0, 420, None, .35)
    r = F.est("gb_fiche", "gb_rouge", "gb_vert", "gb_canard", "jaune_vif", "gb_orange"); voile(F, r, .024, 1.6, 421); creux(F, r, .24, (.060, .045, .035), .55, 422, .4); rayures(F, F.est("gb_fiche"), 34, (.10, .55), (.66, .20, .19), .46, 0, 423, None, .40)


def _metaux(F, k=1.0):
    for f in ("acier_nu", "acier_usine", "cadmium_jaune", "visserie", "bronze", "cuivre", "or_verin"): creux(F, F.est(f), .32 * k, (.080, .055, .034), .66, 431, .3)
    m = F.est("gb_zingue", "inox", "inox_poli", "plaque_alu", "isolant_alu", "gb_chrome"); voile(F, m, .045, 1.4, 432); creux(F, m, .26 * k, (.090, .084, .074), .60, 433, .5); poussiere(F, m, .09, POUSSIERE, 434, 1.8)
    n = F.est(*PLASTIQUES); voile(F, n, .03, 1.6, 437); poussiere(F, n, .11, POUSSIERE, 438, 1.6)


def _moteur(F):
    a = F.est("gb_carter", "gb_alu_aillettes", "alu_coule"); voile(F, a, .045, 1.8, 441); poussiere(F, a, .15, POUSSIERE, 442, 1.8); creux(F, a, .42, (.085, .072, .054), .62, 443, .6)
    n = F.est("gb_noir_moteur"); voile(F, n, .030, 2.0, 444); poussiere(F, n, .13, POUSSIERE, 445, 1.8); creux(F, n, .24, (.050, .042, .032), .52, 446, .6)
    tout = ~F.vide; foyer(F, tout & F.est("gb_noir_moteur", "gb_carter"), (0, 556 * MM, 240 * MM), 1.5, .22, GRAS, .30, 1.6, 447)      # goutte d'huile essuyée sous le bouchon de remplissage [E]
    foyer(F, F.est("inox_poli", "inox_bleui", "gb_jaune", "gb_noir"), (150 * MM, 88 * MM, 280 * MM), 1.7, .34, SUIE, .72, .0, 448, maille=.8)      # bout du pot : noir de fumée, léger


def _roulants(F):
    p = F.est("gb_pneu"); voile(F, p, .025, .8, 451); bande = np.zeros(p.shape, np.float32)      # bande de roulement grisée par le bitume, flancs plus noirs ; poussière régulière, sans nuages
    for x, y, a in ((G.ROUE_AR["x"], G.H_AR, G.ROUE_AR["a"]), (-G.ROUE_AR["x"], G.H_AR, G.ROUE_AR["a"]), (0.0, G.H_AV, G.ROUE_AV["a"])): r = np.hypot(F.P[..., 1] - y * MM, F.P[..., 2] - a * MM); bande = np.maximum(bande, marche(r, (y - 11) * MM, (y - 2) * MM) * (np.abs(F.P[..., 0] - x * MM) < 1.4) * (r < (y + 4) * MM))
    k = p * np.clip(.34 + .10 * br(F, p, (.45, .45, .45), 4, 452), 0, 1); F.teinte(k * (.12 + .26 * bande), (.135, .124, .106), .88); creux(F, p, .30, (.120, .104, .082), .62, 453, .4)
    j = F.est("gb_jante"); voile(F, j, .030, 2.0, 454); k = j * np.clip(.16 + .40 * br(F, j, (1.3, 1.3, 1.3), 4, 455), 0, 1); F.teinte(k * .22, TERRE, .72); creux(F, j, .26, (.070, .060, .046), .55, 456, .5)
    for x in (G.ROUE_AR["x"] + 14, -G.ROUE_AR["x"] - 14): foyer(F, j, (x * MM, G.H_AR * MM, G.ROUE_AR["a"] * MM), 1.25, .22, GRAS, .34, .0, 457)      # graisse au bord des moyeux


def _articulations(F):
    """gras essuyé autour des axes : timon, charnières du capot, grenouillères"""
    m = F.est("gb_jaune", "gb_zingue", "cadmium_jaune"); A = [(0.0, G.AXE_TIMON[0][1] * 25.4, G.AXE_TIMON[0][2] * 25.4, (1, 0, 0), .75)]
    for x, h, a, axe, r in A: foyer(F, m & (np.abs(np.abs(F.P[..., 0]) - 55 * MM) < .55), (x * MM, h * MM, a * MM), r, .20, GRAS, .34, .5, 461, axe=axe)
    for s in (1, -1): foyer(F, m, (s * 245 * MM, 168 * MM, 294 * MM), 1.0, .14, GRAS, .36, .4, 462)


def _cables(F):
    g = F.est("gb_gaine"); voile(F, g, .05, 1.2, 471); k = g * np.clip(-.08 + .42 * br(F, g, (1.6, 1.0, 1.6), 4, 472), 0, 1); F.teinte(k * .20, (.120, .106, .086), .82)      # la gaine traîne par terre : poussière grise, plus forte par endroits


def _doigts(F):
    """traces de doigts autour des commandes et des poignées : plus lisses, à peine plus claires"""
    import mouvement as K
    p = F.est("gb_noir", "gb_rouge", "plastique_noir", "gb_vert", "gb_canard", "gb_gris")
    for g, r in (("CLE", 1.7), ("BOUTON_DC", 1.7), ("BOUTON_AC", 1.7), ("BOUTON_RESET", 1.3), ("ARRET_URGENCE", 2.0)):
        d = np.linalg.norm(F.P - np.asarray(K.GROUPES[g]["origine"], np.float32), axis=-1) / r; m = p & (d < 2)
        if m.any(): k = np.where(m, np.exp(-d * d * 1.4) * np.clip(.4 + .5 * br(F, m, (.4, .4, .4), 4, 481), 0, 1), 0); F.orm[..., 1] = np.clip(F.orm[..., 1] - .13 * k, .08, 1); F.teinte(k * .05, (.10, .09, .08))


def ATLAS_P(F): _peintures(F); _metaux(F, .9); _articulations(F); _doigts(F)
def ATLAS_N(F): _peintures(F); _metaux(F, 1.1); _moteur(F); _roulants(F); _articulations(F); _cables(F)
def RELIEF_N(F): return relief_pneus(F.P, F.est("gb_pneu"))
