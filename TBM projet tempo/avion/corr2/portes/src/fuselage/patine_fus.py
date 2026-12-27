# -*- coding: utf-8 -*-
"""Patine du fuselage : avion en service, tres bien entretenu. Outils et repere : patine.py. Tout est place dans l'espace de l'avion.
Observations : N330KT et F-HAHF (salons), N961PG et OE-EMH (en exploitation) : peinture lustree ; voile de poussiere sur les dessus ; trainees fines sous le ventre et derriere les fentes ;
marchepieds et seuils un peu rayes par les chaussures ; gomme des degivreurs ternie, brillante la ou l'air l'essuie. Cuirs, garnitures et moquette sont unis et propres sur toutes les photos de cabine : presque aucune salissure."""
import numpy as np
from patine import *

PORTES = (((22.0, -15.0, -218.0), 15.0), ((21.0, -11.0, -130.0), 10.0))          # la ou l'on entre : seuils de la porte de cabine et de la porte pilote


def _peinture(F, ventre=1.0):
    p = F.est("fuselage_ext", "ventre_ext", "vis_peinte")
    if not p.any(): return
    X, Y, Z = F.P[..., 0], F.P[..., 1], F.P[..., 2]; dessus, dessous = np.clip(F.N[..., 1], 0, 1), np.clip(-F.N[..., 1], 0, 1); voile(F, p, .022, 9.0, 81); poussiere(F, p, .045, (.40, .36, .29), 82, 6.0)
    b = br(F, p, (.55, 8.0, 20.0), 4, 83); k = p * dessous * marche(np.abs(X), 15.0, 5.0) * marche(Z, -88.0, -100.0) * np.clip(-.25 + .55 * b, 0, 1) * ventre; F.teinte(k * .30, (.070, .062, .050), .38)          # trainees sous le ventre, derriere le puits de train
    creux(F, p, .30, (.045, .038, .030), .55, 84, .8); eclats(F, p & (Z > -100) & (Y < 0), .010, (.012, .034), None, 85); eclats(F, p & (Y < -20), .016, (.010, .034), None, 86)
    v = F.est("vis_peinte"); eclats(F, v, 1.2, (.008, .026), None, 87, (((.42, .42, .43), .6), ((.10, .095, .085), .4)))


def _metaux(F, k=1.0):
    for f in ("acier_nu", "acier_phosphate", "cadmium_jaune", "visserie", "bronze"): creux(F, F.est(f), .50 * k, (.080, .045, .022), .68, 91, .35)
    m = F.est("alu_brut", "alu_brosse", "inox"); voile(F, m, .06, 1.4, 92); creux(F, m, .42 * k, (.070, .062, .052), .60, 93, .5); po = F.est("alu_poli_ext"); voile(F, po, .02, 3.0, 92); creux(F, po, .20 * k, (.070, .068, .066), .40, 93, .5); rayures(F, m | po, 90, (.10, .9), (.70, .70, .70), .28, 1.0, 94, None, .45 * k)
    poussiere(F, F.est("joint_caoutchouc", "caoutchouc_noir", "joint_noir"), .16, (.20, .18, .15), 95, 2.0); poussiere(F, F.est("degivreur"), .05, (.20, .18, .15), 95, 6.0)


def _passage(F, noms, force=1.0):
    """usure au passage : rayures claires et semelles noires pres des portes."""
    m = F.est(*noms)
    if not m.any(): return
    pr = np.zeros(m.shape, np.float32)
    for p, r in PORTES: pr = np.maximum(pr, np.exp(-(np.linalg.norm(F.P - np.asarray(p, np.float32), axis=-1) / r) ** 2))
    ho = m & (F.N[..., 1] > .6); b = br(F, m, (3.0, 2.0, 3.0), 4, 101); F.teinte(m * pr * np.clip(.15 + .4 * b, 0, 1) * .34 * force, (.120, .104, .082), .66); rayures(F, ho & (pr > .3), 130, (.2, 1.6), (.030, .029, .028), .6, 0, 102, None, .40 * force)


def _bois(F):
    """placage de noyer verni : fibres etirees dans la longueur, veines plus sombres et irregulieres."""
    m = F.est("bois_vernis")
    if not m.any(): return
    f = br(F, m, (.10, .10, 7.0), 3, 151); v = br(F, m, (.55, .55, 16.0), 3, 152); k = np.clip(1 + .16 * f, .5, 1.6) * (1 - .55 * marche(np.abs(np.sin(2.3 * v + .5 * f)), .80, .99)); F.c[m] *= k[m][:, None]


def _feutre(F):
    """feutre du coffre avant : gris chine, fibres claires et sombres melees [P] coffre d'un TBM 960."""
    m = F.est("garniture_grise") & (F.P[..., 2] > -97) & (F.P[..., 2] < -72)
    if not m.any(): return
    b = br(F, m, (.09, .09, .16), 2, 153); g = br(F, m, (.9, .9, 2.6), 3, 154); F.c[m] = np.clip(F.c[m] * .74 * (1 + .13 * b[m] + .05 * g[m])[:, None], .02, .6); F.orm[..., 1][m] = .92


def peau(F):
    _peinture(F); _metaux(F); m = F.est("primaire_vert"); voile(F, m, .05, 3.0, 111); poussiere(F, m, .25, (.24, .21, .16), 112, 3.0); a = F.est("antenne_blanche", "composite_blanc", "autocollant_blanc"); voile(F, a, .03, 2.0, 113); creux(F, a, .35, (.10, .085, .065), .60, 114, .6)


def empennage(F):
    _peinture(F, .5); _metaux(F); a = F.est("antenne_blanche", "composite_blanc", "autocollant_blanc"); voile(F, a, .03, 2.0, 121); creux(F, a, .35, (.10, .085, .065), .60, 122, .6)
    d = F.est("degivreur")
    if d.any(): b = br(F, d, (6.0, 6.0, 6.0), 2, 123); F.orm[..., 1] = np.where(d, np.clip(.40 + .012 * b + .06 * np.clip(-F.N[..., 2], 0, 1), .3, .6), F.orm[..., 1]); eclats(F, d & (F.N[..., 2] > .5), .06, (.012, .040), None, 124, (((.045, .042, .038), 1.0),))


def ouvrants(F):
    _peinture(F); _metaux(F); g = F.est("cadre_porte_gris", "soute_gris", "soute_blanc", "primaire_vert"); voile(F, g, .03, 2.5, 131); creux(F, g, .24, (.100, .088, .070), .50, 132, 1.0); poussiere(F, g, .08, (.28, .24, .18), 133, 2.4); eclats(F, g, .10, (.010, .036), None, 134)
    _passage(F, ("cadre_porte_gris", "alu_brosse", "inox", "alu_brut")); t = F.est("antiderapant"); poussiere(F, t, .16, (.12, .108, .090), 135, 1.1); F.teinte(t * np.clip(F.N[..., 1], 0, 1) * np.clip(-.1 + .5 * br(F, t, (.9, .9, .9), 4, 136), 0, 1) * .14, (.080, .075, .068), .80)
    _cabine(F, 137)


def _cabine(F, g):
    """garnitures et plastiques : a peine un voile ; une trace d'ombre au fond des joints, dans le ton de la matiere (une crasse unique ferait des nuages clairs sur le noir)."""
    n = F.est("garniture_claire", "garniture_grise", "garniture_noire", "cadre_porte_gris", "plastique_blanc", "plastique_noir"); voile(F, n, .010, 3.0, g); creux(F, F.est("garniture_claire", "cadre_porte_gris", "plastique_blanc"), .10, (.26, .24, .20), .34, g + 1, 1.6); _bois(F); _feutre(F)


def cabine(F):
    _cabine(F, 141); _metaux(F, .35)
    s = F.est("cuir_clair"); voile(F, s, .018, 1.6, 143); creux(F, s, .16, (.200, .150, .100), .36, 144, 1.0); voile(F, F.est("cuir_noir"), .005, 3.0, 147); m = F.est("moquette")
    if m.any(): b = br(F, m, (1.6, 1.0, 1.6), 4, 145); F.c[m] *= (1 + .05 * np.clip(b[m], -2, 2))[:, None]; poussiere(F, m, .05, (.10, .092, .080), 146, 2.2)
    _passage(F, ("moquette",), .22)
