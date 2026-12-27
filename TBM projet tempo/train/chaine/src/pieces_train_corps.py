# train factice : une piece simple par groupe, pour essayer la chaine
import numpy as np, math
from geo import *
from formes import *
import cotes_train as K


def pieces():
    L = []; a = lambda p, nom, os_, atlas="T", **k: L.append(dict(p=p, nom=nom, os_=os_, libelle="Essai " + nom, ref="[E]", atlas=atlas, **k))
    cyl = lambda p, q, r, fin, n=32: revolution([(0, 0), (0, r - .05), (.05, r), (float(np.linalg.norm(np.subtract(q, p))) - .05, r), (float(np.linalg.norm(np.subtract(q, p))), r - .05), (float(np.linalg.norm(np.subtract(q, p))), 0)], n, fin).T(repere(p, np.subtract(q, p), (1, 0, 0) if abs(np.subtract(q, p)[0]) < .9 * np.linalg.norm(np.subtract(q, p)) else (0, 0, 1)))
    a(cyl(K.t(0, 14.2, 0), K.t(0, 29.1, 0), 1.9, "train_blanc", 48), "CORPS_FUT", "JAMBE"); a(cyl(K.t(-6, 27.3, 0), K.t(6, 27.3, 0), .5, "acier_nu"), "CORPS_TOURILLONS", "JAMBE")
    a(cyl(K.t(2, 19.5, 3), K.t(2, 19.5, 4.2), 2.4, "phare_corps", 48) + cyl(K.t(2, 19.5, 4.22), K.t(2, 19.5, 4.3), 1.0, "phare_diode"), "PHARE_CORPS", "JAMBE")
    a(cyl(K.t(2, 19.5, 4.32), K.t(2, 19.5, 4.42), 2.2, "phare_glace", 48), "PHARE_GLACE", "JAMBE")
    a(cyl(K.t(0, 12.3, 0), K.t(0, 14.0, 0), 1.5, "train_blanc", 40), "BAS_COLLIER", "TOURNANT"); a(cyl(K.t(0, 6.0, 0), K.t(0, 12.2, 0), 1.2, "chrome", 40) + cyl(K.t(0, 0, 0), K.t(4.9, 0, 0), .6, "acier_nu"), "BAS_TIGE", "COULISSANT")
    a(cyl(K.t(*K.COMPAS_HAUT_T), K.t(*np.add(K.COMPAS_HAUT_T, (0, -2, 3))), .4, "train_blanc", 16), "BAS_COMPAS_HAUT", "COMPAS_HAUT"); a(cyl(K.t(*K.COMPAS_BAS_T), K.t(*np.add(K.COMPAS_BAS_T, (0, 2, 3))), .4, "train_blanc", 16), "BAS_COMPAS_BAS", "COMPAS_BAS")
    pneu = tore(0, 6.0, 2.6, n=64, m=32, fin="pneu").T(repere(K.t(0, 0, 0), K.dt(1, 0, 0), K.dt(0, 1, 0))); a(pneu, "ROUE_PNEU", "ROUE", "R")
    jante = revolution([(-1.8, .7), (-1.8, 3.6), (-1.5, 3.8), (1.5, 3.8), (1.8, 3.6), (1.8, .7)], 64, "jante_argent").T(repere(K.t(0, 0, 0), K.dt(1, 0, 0), K.dt(0, 1, 0))); a(jante, "ROUE_JANTE", "ROUE", "R", ouvert=1)
    v, o = np.array(K.VERIN_AR), np.array(K.AXE_VERIN); u = (o - v) / np.linalg.norm(o - v); a(cyl(v, v + u * 17, 1.1, "train_blanc"), "VERIN_CORPS", "VERIN_CORPS"); a(cyl(v + u * 16, o, .55, "chrome"), "VERIN_TIGE", "VERIN_TIGE")
    a(cyl(np.add(K.ARBRE, (-4.35, 0, 0)), np.add(K.ARBRE, (4.6, 0, 0)), .5, "acier_nu"), "TRAPPE_ARBRE", "ARBRE_PORTES", "S")
    for c, l in ((1, "G"), (-1, "D")):
        p, ax = K._charniere(c)[:2]; p = np.array(p, float); ax = np.array(ax, float) / np.linalg.norm(ax)
        a(boite(.06, 9, 40, "ventre_noir") .T(repere(p + np.array([0, -5.0, 0]), ax, (1, 0, 0))) if False else cyl(p + ax * -18 + np.array([c * 1.0, -4, 0]), p + ax * 18 + np.array([c * 1.0, -4, 0]), 2.0, "ventre_noir", 40), "TRAPPE_" + l, "PORTE_" + l, "S")
        b, q = np.array(K._bout(c, 0)), np.array(K._pt(K.m_porte(c, K.ouverture(c)), K.accroche(c))); a(cyl(b, q, .2, "acier_phosphate", 12), "TRAPPE_BIELLE_" + l, "BIELLE_PORTE_" + l, "S")
        a(cyl(K.t(c * K.DIR_ARBRE["x"], 28, K.DIR_ARBRE["z"]), K.t(c * K.DIR_ARBRE["x"], 31, K.DIR_ARBRE["z"]), .4, "acier_nu", 16), "DIR_LEVIER_" + l, "LEVIER_GALET_" + l)
    a(cyl(K.t(*K.AMORT["fixe"]), K.t(*K.AMORT["mobile"]), .4, "alu_brut", 16), "DIR_AMORT_CORPS", "AMORT_CORPS"); a(cyl(K.t(*K.AMORT["fixe"]), K.t(*K.AMORT["mobile"]), .2, "chrome", 12), "DIR_AMORT_TIGE", "AMORT_TIGE")
    a(cyl(K.bout_liaison(-1), K.bout_liaison(1), .3, "acier_nu", 16), "DIR_LIAISON", "BIELLE_LIAISON"); a(cyl(K.BIELLE_DIR_AV, K.RELAIS_A, .3, "alu_brut", 16), "DIR_BIELLE", "BIELLE_DIRECTION")
    a(cyl(K.RELAIS_P, np.add(K.RELAIS_P, (0, 1, 0)), .4, "acier_nu", 16), "DIR_RELAIS", "LEVIER_RELAIS"); a(cyl(K.RELAIS_A, np.add(K.RELAIS_A, (0, 0, -6)), .4, "alu_brut", 16), "DIR_RESSORT", "BIELLE_RESSORT")
    a(cyl((-6, -20, -60), (-6, -20, -95), 1.5, "soute_gris"), "PUITS_PAROI", "FIXE", "S"); a(cyl((-6, -33, -80), (6, -33, -80), 1.5, "ventre_noir"), "VENTRE_ARRIERE", "FIXE", "S"); a(cyl((4, -20, -65), (4, -20, -70), 1.0, "train_blanc"), "ATTACHE_TUBES", "FIXE")
    return L
