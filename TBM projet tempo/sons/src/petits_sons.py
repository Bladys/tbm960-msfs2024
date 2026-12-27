# -*- coding: utf-8 -*-
"""Vent, roulement et petits bruits de l'avion : pompe, volets, train, portes, touchers, alarmes. Tout est calculé."""
import numpy as np

from commun import FE
from outils_sons import Boucle, Coup, notes


def vent_int_g(nom="vent_int_g"):
    b = Boucle(nom, 9.0)
    return b.bruit([(30, -40), (70, -14), (140, -5), (280, 0), (560, 0), (1100, -5), (2200, -13), (4400, -23),
                    (9000, -42)]) * b.lent(0.12, 1.2, 0.8)


def vent_int_d():
    return vent_int_g("vent_int_d")


def vent_ext():
    b = Boucle("vent_ext", 9.0)
    return b.bruit([(30, -40), (70, -14), (140, -6), (280, -1), (560, 0), (1100, -2), (2200, -7), (4400, -14),
                    (9000, -28), (14000, -50)]) * b.lent(0.12, 1.2, 0.9)


def roulement(nom, profil):
    b = Boucle(nom, 7.0)
    return b.bruit(profil) * b.lent(1.5, 14.0, 1.6)


def roulement_int():
    return roulement("roulement_int", [(15, -30), (28, -3), (55, 0), (110, -2), (220, -5), (440, -9), (880, -16),
                                       (1800, -27), (5000, -50)])


def roulement_ext():
    return roulement("roulement_ext", [(20, -30), (40, -8), (80, -3), (160, -2), (320, -1), (640, 0), (1300, -4),
                                       (2600, -12), (6000, -28), (12000, -55)])


def moteur_electrique(nom, duree, f0, raies_db, profil, niveau_raies):
    b = Boucle(nom, duree)
    s = b.bruit(profil) * b.lent(0.5, 8.0, 0.5)
    r = b.raies([(f0 * k, a) for k, a in raies_db], flou=0.7, part=0.35)
    return s + r / np.sqrt(np.mean(r ** 2)) * 10 ** (niveau_raies / 20)


def pompe_carburant():
    return moteur_electrique("pompe_carburant", 4.0, 96.0, [(1, 0), (2, -2), (3, -9), (4, -8), (6, -16), (8, -20)],
                             [(50, -30), (100, -4), (200, 0), (400, -3), (800, -9), (1600, -18), (4000, -38)], 3.0)


def volets_moteur():
    return moteur_electrique("volets_moteur", 4.0, 142.0,
                             [(1, -2), (2, 0), (3, -7), (4, -6), (5, -14), (6, -13), (8, -20)],
                             [(60, -30), (130, -5), (260, 0), (520, 0), (1000, -5), (2000, -14), (5000, -34)], 3.0)


def train_mouvement():
    return moteur_electrique("train_mouvement", 4.0, 58.0,
                             [(1, -2), (2, 0), (3, -8), (4, -3), (6, -11), (8, -11), (12, -19)],
                             [(25, -30), (50, -3), (100, 0), (200, -1), (400, -3), (800, -8), (1600, -16), (5000, -36)],
                             1.0)


def train_verrou():
    c = Coup("train_verrou", 0.62)
    grave = [(74, 0, 0.075), (148, -3, 0.05), (262, -7, 0.034), (515, -13, 0.018), (1130, -21, 0.008)]
    c.choc(0.0, [(f * 1.18, a, tau) for f, a, tau in grave], niveau=-5)
    c.choc(0.095, grave)
    c.souffle(0.095, 0.001, 0.012, [(150, -20), (400, 0), (1200, -4), (3500, -20)], -17)
    return c.fin()


def toucher(nom, f, cri, niveau_cri):
    """Pneu qui se lance (petit cri bref) puis enfoncement de la jambe."""
    c = Coup(nom, 0.95)
    c.souffle(0.0, 0.014, 0.080, [(cri / 3, -26), (cri / 1.4, -4), (cri, 0), (cri * 1.4, -5), (cri * 3, -26)], niveau_cri)
    c.choc(0.025, [(f, -3, 0.13), (f * 1.9, -4, 0.09), (f * 3.4, -8, 0.06), (f * 6.1, -15, 0.03)], attaque=0.010)
    c.souffle(0.03, 0.02, 0.17, [(25, -25), (50, 0), (100, -1), (220, -6), (500, -15), (1500, -32)], -11)
    return c.fin()


def toucher_gauche():
    return toucher("toucher_gauche", 49.0, 830.0, -17)


def toucher_droit():
    return toucher("toucher_droit", 53.0, 910.0, -17)


def toucher_avant():
    return toucher("toucher_avant", 62.0, 1050.0, -20)


def porte_ouverture():
    """Poignée, deux pênes, puis le souffle des vérins qui lèvent la porte."""
    c = Coup("porte_ouverture", 1.7)
    clic = [(310, 0, 0.022), (690, -4, 0.014), (1480, -11, 0.007)]
    c.choc(0.0, clic, niveau=-3)
    c.choc(0.13, clic + [(120, 1, 0.05)])
    c.souffle(0.2, 0.22, 0.42, [(120, -25), (300, -3), (600, 0), (1200, -5), (2400, -14), (6000, -36)], -17)
    return c.fin()


def porte_fermeture():
    """La porte tape doucement sur son joint, puis les pênes s'engagent."""
    c = Coup("porte_fermeture", 0.85)
    c.choc(0.0, [(68, 0, 0.085), (133, -3, 0.055), (247, -9, 0.03), (560, -17, 0.014)], attaque=0.003)
    c.souffle(0.0, 0.003, 0.03, [(80, -20), (200, 0), (600, -6), (2000, -24)], -15)
    c.choc(0.17, [(305, -11, 0.02), (680, -14, 0.013), (1450, -21, 0.007)])
    return c.fin()


def alarme_decrochage():
    """Deux coups (rythme de l'annonce « Stall, Stall ») sur le grondement du vibreur de manche. Pas de voix."""
    duree = 1.9
    b = Boucle("alarme_decrochage", duree)
    x = notes(b.n, [(0.0, 0.34, 698.5), (0.48, 0.34, 587.3)], [(1, 0), (2, -11), (3, -19)])
    coups = 42                                    # 22 battements par seconde
    t = (np.arange(b.n) * coups / b.n % 1.0) * duree / coups
    env = np.exp(-t / 0.012) * (1 - np.exp(-t / 0.0015))
    vibreur = env * (np.sin(2 * np.pi * 118 * t) + 0.6 * np.sin(2 * np.pi * 236 * t) + 0.25 * np.sin(2 * np.pi * 470 * t))
    x = x + 0.42 * (vibreur - np.mean(vibreur))
    return x - np.mean(x)


def alarme_survitesse():
    """Trois notes montantes (rythme de « O-ver-speed »), répétées. Pas de voix."""
    n = int(1.5 * FE)
    x = notes(n, [(0.0, 0.15, 784.0), (0.19, 0.15, 784.0), (0.38, 0.30, 1046.5)], [(1, 0), (2, -13), (3, -22)])
    return x - np.mean(x)
