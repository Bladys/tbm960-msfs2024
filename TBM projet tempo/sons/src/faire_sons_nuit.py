# -*- coding: utf-8 -*-
"""TBM 960 : fabrique tous les sons par synthèse, puis écrit les fichiers sound.xml.

    venv\\Scripts\\python.exe -X utf8 sons\\src\\faire_sons.py

Aucun enregistrement n'entre ici : chaque son est une somme de raies et de bruits calculés.
Les boucles sont périodiques sur leur longueur (nombre entier de cycles), donc sans raccord.
La graine est fixe : deux exécutions donnent les mêmes fichiers, octet pour octet.

Niveaux : on donne la sonie voulue (LUFS) à chaque point d'une courbe de volume ; le programme
en déduit le niveau du wav et les valeurs Output. Le wav est réglé au plus fort niveau utile :
la courbe ne fait que baisser, et un à-coup du simulateur au premier déclenchement reste limité.
"""
import os
import zlib
from xml.sax.saxutils import quoteattr

import numpy as np

from commun import FE, db, ecrire_wav, sonie_boucle, sonie_momentanee_max

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(os.path.dirname(ICI), "sortie", "sound")
PRESET = os.path.join(os.path.dirname(ICI), "sortie", "preset_sound")

GRAINE = 960
GAIN_GENERAL_DB = 0.0      # à monter ou baisser si TOUT est trop faible ou trop fort dans le jeu (essayé de -6 à +6)
TETE = 0.12                # silence au début des sons uniques : le simulateur saute environ 0,1 s

# Régimes auxquels les boucles sont fabriquées (hauteur 1,0) ; le jeu les accélère de 0,5 à 2 fois
NP0 = 1000.0               # hélice : couvre 500 à 2 000 tr/min
NP_VOL = 1925.0            # régime unique en vol ; les profils de bruit de l'hélice sont donnés à ce régime
NP0_LIBRE = 200.0          # hélice qui ralentit, moteur éteint : 100 à 400 tr/min
NG0_TURBINE = 45.0         # turbine : 22,5 à 90 % de Ng
NG0_DEMARREUR = 22.0       # démarreur : 11 à 44 % de Ng
PALES = 5
NG100 = 37468.0 / 60.0     # générateur de gaz à 100 %, tours par seconde
AUBES = 16                 # raie du compresseur mesurée à 16 fois le régime Ng


# =========================================================================== outils
def hasard(nom):
    return np.random.default_rng([GRAINE, zlib.crc32(nom.encode("utf-8"))])


def forme(profil):
    """Profil [(Hz, dB par octave)] vers une densité d'amplitude ; un profil plat donne un bruit rose."""
    lx = np.log2([p[0] for p in profil])
    ly = np.array([p[1] for p in profil], float)

    def g(f):
        f = np.maximum(f, 0.01)
        niveau = np.interp(np.log2(f), lx, ly)
        niveau = niveau - 24 * np.maximum(lx[0] - np.log2(f), 0) - 24 * np.maximum(np.log2(f) - lx[-1], 0)
        return 10 ** ((niveau - 10 * np.log10(f)) / 20)
    return g


class Boucle:
    """Son sans fin : tout y a un nombre entier de cycles, la fin rejoint donc le début."""

    def __init__(s, nom, duree):
        s.rng = hasard(nom)
        s.n = int(round(duree * FE))
        s.duree = s.n / FE
        s.f = np.fft.rfftfreq(s.n, 1.0 / FE)

    def bruit_en_vol(s, profil):
        """Profil donné tel qu'on l'entend à 1 925 tr/min : on le ramène au régime de fabrication."""
        return s.bruit([(f * NP0 / NP_VOL, a) for f, a in profil])

    def raies(s, liste, flou=0.0, part=0.0):
        """liste : (Hz, dB). part : raies voisines (largeur flou, Hz) qui donnent un léger battement."""
        S = np.zeros(s.n // 2 + 1, complex)
        for f, niveau in liste:
            k = int(round(f * s.duree))
            a = 10 ** (niveau / 20)
            S[k] += a * np.exp(2j * np.pi * s.rng.random())
            if part:
                m = max(1, int(round(3 * flou * s.duree)))
                dk = np.arange(-m, m + 1)
                dk = dk[dk != 0]
                g = (s.rng.standard_normal(dk.size) + 1j * s.rng.standard_normal(dk.size))
                g = g * np.exp(-0.5 * (dk / (flou * s.duree)) ** 2)
                S[k + dk] += g * a * part / np.sqrt(np.sum(np.abs(g) ** 2))
        return np.fft.irfft(S * s.n / 2, s.n)

    def bruit(s, profil):
        S = (s.rng.standard_normal(s.f.size) + 1j * s.rng.standard_normal(s.f.size)) * forme(profil)(s.f)
        S[0] = 0
        if s.n % 2 == 0:
            S[-1] = 0
        x = np.fft.irfft(S, s.n)
        return x / np.sqrt(np.mean(x ** 2))

    def lent(s, fmin, fmax, profondeur_db):
        """Ondulation lente et irrégulière du niveau, en dB efficaces."""
        S = (s.rng.standard_normal(s.f.size) + 1j * s.rng.standard_normal(s.f.size))
        S = np.where((s.f >= fmin) & (s.f <= fmax), S, 0)
        x = np.fft.irfft(S, s.n)
        return 10 ** (profondeur_db * x / np.sqrt(np.mean(x ** 2)) / 20)

    def cadence(s, f, m):
        """Modulation régulière (passage des pales) de profondeur m."""
        k = int(round(f * s.duree))
        return 1 + m * np.cos(2 * np.pi * (k * np.arange(s.n) / s.n + s.rng.random()))


def debut_calme(x):
    """Fait tourner la boucle pour qu'elle commence à un passage par zéro, là où elle est la plus faible."""
    n, m = x.size, 441
    c = np.concatenate([[0.0], np.cumsum(np.concatenate([x[-m:], x, x[:m]]) ** 2)])
    i = int(np.argmin(c[2 * m:2 * m + n] - c[:n]))
    j = (i + np.arange(-200, 200)) % n
    zero = j[(x[j] <= 0) & (x[(j + 1) % n] > 0)]
    if zero.size:
        d = np.abs((zero - i + n // 2) % n - n // 2)
        i = int((zero[np.argmin(d)] + 1) % n)
    return np.roll(x, -i)


class Coup:
    """Son joué une seule fois, précédé d'un court silence."""

    def __init__(s, nom, duree):
        s.b = Boucle(nom, TETE + duree)
        s.n = s.b.n
        s.t = np.arange(s.n) / FE - TETE
        s.x = np.zeros(s.n)

    def choc(s, t0, modes, attaque=0.0015, niveau=0.0):
        """modes : (Hz, dB, durée d'extinction en s)."""
        t = np.maximum(s.t - t0, 0)
        for f, a, tau in modes:
            s.x += 10 ** ((a + niveau) / 20) * (1 - np.exp(-t / attaque)) * np.exp(-t / tau) * np.sin(2 * np.pi * f * t)

    def souffle(s, t0, montee, tau, profil, niveau):
        t = np.maximum(s.t - t0, 0)
        s.x += 10 ** (niveau / 20) * s.b.bruit(profil) * (1 - np.exp(-t / montee)) * np.exp(-t / tau)

    def fin(s):
        m = int(0.08 * FE)
        s.x[-m:] *= 0.5 * (1 + np.cos(np.pi * np.arange(1, m + 1) / m))
        poids = np.abs(s.x) + 1e-9 * (s.t > 0)
        s.x -= poids * np.sum(s.x) / np.sum(poids)      # moyenne nulle sans toucher au silence
        return s.x


def notes(n, liste, harmoniques, montee=0.008, chute=0.05):
    """Suite de notes douces : (début s, durée s, Hz)."""
    t = np.arange(n) / FE
    x = np.zeros(n)
    for t0, d, f in liste:
        u = t - t0
        env = np.clip(u / montee, 0, 1) * np.clip((d - u) / chute, 0, 1)
        env = 0.5 - 0.5 * np.cos(np.pi * env)
        for h, a in harmoniques:
            x += env * 10 ** (a / 20) * np.sin(2 * np.pi * f * h * u)
    return x


# ====================================================================== les sons
def helice(nom, harmoniques, souffle, niveau_souffle, creux):
    """Raie de passage de pale et ses harmoniques, tour de l'arbre très discret, souffle rythmé par les pales."""
    b = Boucle(nom, 10.8)
    tour = NP0 / 60.0
    liste = [(tour * PALES * (i + 1), a) for i, a in enumerate(harmoniques)]
    x = b.raies(liste, flou=0.25, part=0.11)
    x += b.raies([(tour, -27), (2 * tour, -36), (4 * tour, -34), (6 * tour, -34)], flou=0.2, part=0.3)
    x *= b.lent(0.1, 0.6, 0.35)
    force = np.sqrt(np.mean(x ** 2)) * 10 ** (niveau_souffle / 20)
    return x + force * b.bruit_en_vol(souffle) * b.cadence(tour * PALES, creux) * b.lent(0.1, 1.4, 0.5)


def helice_int():
    return helice("helice_int", [0, -9, -16, -21, -27, -33],
                  [(30, -40), (65, -9), (130, 0), (260, -1), (510, -6), (1020, -13), (2000, -21), (4000, -32),
                   (8000, -45), (16000, -70)], -8.0, 0.5)


def helice_ext():
    return helice("helice_ext", [0, -2, -5, -8, -11, -14, -17, -20, -23, -26, -30, -34],
                  [(30, -40), (90, -13), (180, -6), (360, 0), (730, 0.5), (1460, -1.5), (2900, -7), (5800, -14),
                   (11000, -23), (18000, -45)], -2.5, 0.6)


def combustion_int():
    b = Boucle("combustion_int", 7.0)
    return b.bruit([(18, -40), (32, -9), (60, -1), (120, 0), (240, -3), (480, -9), (960, -17), (1900, -27),
                    (3800, -39), (8000, -58)]) * b.lent(0.3, 6.0, 0.9)


def combustion_ext():
    b = Boucle("combustion_ext", 7.0)
    return b.bruit([(20, -34), (40, -10), (80, -3), (160, 0), (320, 1), (640, 0), (1280, -4), (2560, -9),
                    (5120, -14), (10000, -23), (14000, -45)]) * b.lent(0.4, 9.0, 1.0)


def turbine(nom, souffle, raies_db, niveau_raies):
    b = Boucle(nom, 6.0)
    arbre = NG0_TURBINE / 100 * NG100
    s = b.bruit(souffle) * b.lent(0.2, 3.0, 0.5)
    r = b.raies([(arbre * k, a) for k, a in raies_db], flou=0.9, part=0.35)
    return s + r / np.sqrt(np.mean(r ** 2)) * 10 ** (niveau_raies / 20)


def turbine_int():
    return turbine("turbine_int",
                   [(90, -30), (220, -7), (450, 0), (900, -3), (1800, -10), (3600, -19), (7000, -30), (11000, -55)],
                   [(1, 0), (2, -9), (AUBES, -5)], -10.0)


def turbine_ext():
    return turbine("turbine_ext",
                   [(90, -32), (250, -9), (500, -3), (1000, 0), (2000, 0), (4000, -2), (7000, -4), (10500, -14)],
                   [(1, -14), (2, -20), (AUBES, 0), (20, -13)], -6.0)


def demarreur(nom, souffle, niveau_raies, sifflet):
    b = Boucle(nom, 5.0)
    arbre = NG0_DEMARREUR / 100 * NG100
    s = b.bruit(souffle) * b.lent(0.4, 6.0, 0.6)
    r = b.raies([(arbre, 0), (2 * arbre, -5), (3 * arbre, -10), (5 * arbre, -15), (6 * arbre, -17),
                 (AUBES * arbre, sifflet)], flou=0.8, part=0.4)
    return s + r / np.sqrt(np.mean(r ** 2)) * 10 ** (niveau_raies / 20)


def demarreur_int():
    return demarreur("demarreur_int", [(25, -35), (60, -4), (120, 0), (240, -3), (480, -8), (960, -15),
                                       (2000, -25), (6000, -45)], 0.0, -26)


def demarreur_ext():
    return demarreur("demarreur_ext", [(25, -35), (60, -5), (120, -1), (240, 0), (480, -2), (960, -5),
                                       (2000, -10), (5000, -20), (9000, -40)], -2.0, -14)


def helice_libre():
    """Moteur éteint : le souffle des pales, de plus en plus lent."""
    b = Boucle("helice_libre", 6.0)
    pale = NP0_LIBRE / 60 * PALES
    x = b.bruit([(40, -25), (90, -5), (180, 0), (360, 0), (720, -5), (1400, -12), (3000, -24), (8000, -50)])
    return x * b.cadence(pale, 0.75) * b.lent(0.2, 2.0, 0.6)


def allumage(nom, grave, aigu):
    c = Coup(nom, 2.7)
    c.souffle(0.0, 0.28, 0.75, grave, 0)
    c.souffle(0.10, 0.45, 0.60, aigu, -7)
    return c.fin()


def allumage_int():
    return allumage("allumage_int", [(25, -30), (45, -3), (90, 0), (180, -4), (360, -12), (1000, -28)],
                    [(80, -20), (200, 0), (400, -4), (800, -14), (2500, -40)])


def allumage_ext():
    return allumage("allumage_ext", [(25, -30), (45, -4), (90, 0), (180, -1), (360, -5), (1000, -16), (4000, -40)],
                    [(100, -20), (300, 0), (700, 0), (1500, -6), (4000, -18), (9000, -45)])


def extinction(nom, grave, aigu):
    """La flamme s'éteint : le grondement de l'échappement retombe, l'aigu d'abord."""
    c = Coup(nom, 2.6)
    c.souffle(0.0, 0.03, 0.55, grave, 0)
    c.souffle(0.0, 0.03, 0.28, aigu, -5)
    return c.fin()


def extinction_int():
    return extinction("extinction_int", [(25, -30), (50, -3), (100, 0), (200, -4), (400, -12), (1000, -30)],
                      [(100, -20), (250, 0), (500, -5), (1000, -16), (3000, -40)])


def extinction_ext():
    return extinction("extinction_ext", [(25, -30), (50, -4), (100, 0), (200, 0), (400, -5), (1000, -16), (4000, -42)],
                      [(120, -20), (350, 0), (800, 0), (1600, -6), (4000, -18), (9000, -45)])


def inversion(nom, profil):
    """Pas négatif : l'hélice souffle dans son propre sillage, bruit rugueux et rythmé par les pales."""
    b = Boucle(nom, 9.0)
    return b.bruit_en_vol(profil) * b.cadence(NP0 / 60 * PALES, 0.6) * b.lent(0.5, 5.5, 1.6)


def inversion_int():
    return inversion("inversion_int", [(30, -30), (65, -5), (130, 0), (260, 0), (520, -4), (1050, -11), (2200, -21),
                                       (5800, -42)])


def inversion_ext():
    return inversion("inversion_ext", [(30, -30), (65, -10), (130, -3), (260, 0), (520, 1), (1050, 0), (2200, -4),
                                       (4400, -10), (8700, -18), (17000, -45)])


def vent_int():
    b = Boucle("vent_int", 9.0)
    return b.bruit([(30, -40), (70, -14), (140, -5), (280, 0), (560, 0), (1100, -5), (2200, -13), (4400, -23),
                    (9000, -42)]) * b.lent(0.12, 1.2, 0.8)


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


# ========================================================================= réglages
NP, NG = ("PROP RPM", "RPM", 1), ("TURB ENG N1", "PERCENT", 1)
COUPLE = ("TURB ENG MAX TORQUE PERCENT", "PERCENT", 1)
COUPLE_DIRECT, LB_PI = ("ENG TORQUE", "FOOT POUNDS", 1), 24.42      # écrit dans sound.xml à la place du pourcentage, qui traîne de 10 % par seconde dans le jeu
VI, VS = ("AIRSPEED INDICATED", "KNOTS", 0), ("GROUND VELOCITY", "KNOTS", 0)
MANETTE = ("GENERAL ENG THROTTLE LEVER POSITION", "PERCENT", 1)
TRAIN, VOLET = ("GEAR TOTAL PCT EXTENDED", "PERCENT", 0), ("TRAILING EDGE FLAPS LEFT PERCENT", "PERCENT", 0)
POMPE = ("FUELSYSTEM PUMP ACTIVE", "BOOL", 1)


def rapport(v0):
    """Hauteur exactement proportionnelle au régime, dans les limites du simulateur."""
    return [(0.5 * v0, 0.5), (2.0 * v0, 2.0)]


def son(section, slot, fichier, vue="All", hauteur=None, volume=None, niveau=None, regime=None, **attributs):
    """volume : (variable, [(valeur, LUFS ou None pour le silence)]) ; niveau : LUFS fixe, sans courbe.
    regime : hauteur supposée pour régler le volume quand les deux courbes suivent des variables différentes."""
    unique = slot in ("CombustionStart", "Shutdown") or slot.endswith("_TOUCHDOWN") or attributs.get("Continuous") == "false"
    return dict(section=section, slot=slot, fichier=fichier, vue=vue, hauteur=hauteur, volume=volume,
                niveau=niveau, regime=regime, unique=unique, attributs=attributs)


M = dict(EngineIndex="1")
PERMANENT = dict(MuteOnVPChange="true")          # muet plutôt qu'arrêté quand on change de vue
DEHORS = dict(FullScaleDistance="30")            # au-delà de 30 m, le son faiblit
PRES = dict(FullScaleDistance="8")               # petits bruits : entendus en cabine et tout près de l'avion


def fondu(s):
    return dict(FadeOutType="2", FadeOutTime="%.1f" % s)


def pas_vol(c):                                  # ralenti sol jusqu'à 5 % de couple, régime de vol au-dessus
    return (1100.0 if c <= 5 else NP_VOL) / NP0


SONS = [
    # ---- moteur : préréglages, placés par EngineIndex à la position donnée par engines.cfg
    son("EngineSoundPresets", "Propeller", "helice_int", "Inside", (NP, rapport(NP0)),
        (COUPLE, [(0, -38), (3, -35.5), (15, -31.5), (30, -29.5), (55, -27), (80, -24.8), (100, -21.8)]),
        regime=pas_vol, **M, **fondu(2.0), **PERMANENT),
    son("EngineSoundPresets", "Propeller", "helice_ext", "Outside", (NP, rapport(NP0)),
        (COUPLE, [(0, -34), (3, -31.5), (15, -27.5), (30, -26), (55, -24), (80, -22.6), (100, -20.8)]),
        regime=pas_vol, **M, **fondu(2.0), **PERMANENT, **DEHORS),
    son("EngineSoundPresets", "Combustion", "combustion_int", "Inside", (NG, [(40, 0.85), (100, 1.15)]),
        (NG, [(12, None), (25, -47), (46.5, -41), (58.5, -37.5), (72, -34.5), (85, -31.5), (95, -27.5), (102, -25)]),
        **M, **fondu(1.2), **PERMANENT),
    son("EngineSoundPresets", "Combustion", "combustion_ext", "Outside", (NG, [(40, 0.85), (100, 1.15)]),
        (NG, [(12, None), (25, -40), (46.5, -34), (58.5, -29.8), (72, -28.5), (85, -27.2), (95, -25.5), (102, -24)]),
        **M, **fondu(1.2), **PERMANENT, **DEHORS),
    son("EngineSoundPresets", "JetWhine", "turbine_int", "Inside", (NG, rapport(NG0_TURBINE)),
        (NG, [(18, None), (24, -49), (32, -45), (46.5, -41), (58.5, -38.5), (80, -39), (104, -38)]),
        **M, **PERMANENT),
    son("EngineSoundPresets", "JetWhine", "turbine_ext", "Outside", (NG, rapport(NG0_TURBINE)),
        (NG, [(18, None), (24, -42), (32, -38), (46.5, -33), (58.5, -29), (80, -28.5), (104, -28.5)]),
        **M, **PERMANENT, **DEHORS),
    son("EngineSoundPresets", "NonCombustion", "helice_libre", "Inside", (NP, rapport(NP0_LIBRE)),
        (NP, [(15, None), (60, -52), (200, -45), (400, -42), (1100, -38)]), **M, **fondu(1.0), **PERMANENT),
    son("EngineSoundPresets", "NonCombustion", "helice_libre", "Outside", (NP, rapport(NP0_LIBRE)),
        (NP, [(15, None), (60, -45), (200, -38), (400, -34.5), (1100, -30)]), **M, **fondu(1.0), **PERMANENT, **DEHORS),
    son("EngineSoundPresets", "Starter", "demarreur_int", "Inside", (NG, rapport(NG0_DEMARREUR)),
        (NG, [(0, -52), (2, -43), (7, -38), (15, -36), (30, -37), (46.5, -40), (52, -50)]), **M, **fondu(0.8), **PERMANENT),
    son("EngineSoundPresets", "Starter", "demarreur_ext", "Outside", (NG, rapport(NG0_DEMARREUR)),
        (NG, [(0, -48), (2, -39), (7, -34), (15, -32), (30, -33), (46.5, -36), (52, -46)]),
        **M, **fondu(0.8), **PERMANENT, **DEHORS),
    # (courbes selon Ng : si le simulateur déclenche ces coups trop tard, ils restent muets)
    son("EngineSoundPresets", "CombustionStart", "allumage_int", "Inside",
        volume=(NG, [(5, None), (10, -36), (28, -36), (42, None)]), **M),
    son("EngineSoundPresets", "CombustionStart", "allumage_ext", "Outside",
        volume=(NG, [(5, None), (10, -30), (28, -30), (42, None)]), **M, **DEHORS),
    son("EngineSoundPresets", "Shutdown", "extinction_int", "Inside", volume=(NG, [(18, None), (42, -35)]), **M),
    son("EngineSoundPresets", "Shutdown", "extinction_ext", "Outside", volume=(NG, [(18, None), (42, -28)]), **M, **DEHORS),
    # ---- alarmes
    son("MiscellaneousSounds", "STALL_WARNING", "alarme_decrochage", "Inside", niveau=-19, Continuous="true", **fondu(0.1)),
    son("MiscellaneousSounds", "OVERSPEED_WARNING_SOUND", "alarme_survitesse", "Inside", niveau=-20,
        Continuous="true", **fondu(0.1)),
    # ---- sol
    son("GroundSounds", "GROUND_ROLL", "roulement_int", "Inside", (VS, [(0, 0.6), (120, 1.4)]),
        (VS, [(0.5, None), (4, -46), (12, -40), (30, -34), (60, -30), (90, -27.5), (130, -26)]), **fondu(0.3), **PERMANENT),
    son("GroundSounds", "GROUND_ROLL", "roulement_ext", "Outside", (VS, [(0, 0.6), (120, 1.4)]),
        (VS, [(0.5, None), (4, -47), (12, -42), (30, -36), (60, -32), (90, -30), (130, -28.5)]),
        **fondu(0.3), **PERMANENT, FullScaleDistance="15"),
    # (volume selon la vitesse : muet à l'arrêt, donc pas de choc quand l'avion apparaît sur le parking)
    son("GroundSounds", "LEFT_TOUCHDOWN", "toucher_gauche", volume=(VS, [(5, None), (30, -32), (65, -25.5)]), FullScaleDistance="15"),
    son("GroundSounds", "RIGHT_TOUCHDOWN", "toucher_droit", volume=(VS, [(5, None), (30, -32), (65, -25.5)]), FullScaleDistance="15"),
    son("GroundSounds", "CENTER_TOUCHDOWN", "toucher_avant", volume=(VS, [(5, None), (30, -34), (65, -28)]), FullScaleDistance="15"),
    # ---- sons liés à une variable, boucle ou coup unique dit par Continuous
    son("SimVarSounds", "custom_misc_sound_01", "vent_int", "Inside", (VI, [(50, 0.8), (266, 1.2)]),
        (VI, [(30, None), (60, -48), (90, -42), (130, -37), (170, -33.5), (210, -31), (266, -28)]),
        declencheur=VI, plages=[(25, None)], Continuous="true", **fondu(0.5), **PERMANENT),
    son("SimVarSounds", "custom_misc_sound_02", "vent_ext", "Outside", (VI, [(50, 0.8), (266, 1.2)]),
        (VI, [(30, None), (60, -46), (90, -40), (130, -35.5), (170, -32), (210, -30), (266, -27.5)]),
        declencheur=VI, plages=[(25, None)], Continuous="true", **fondu(0.5), **PERMANENT, **DEHORS),
    son("SimVarSounds", "custom_misc_sound_03", "inversion_int", "Inside", (NP, rapport(NP0)),
        (NP, [(900, None), (1200, -36), (1600, -29), (1925, -25.5)]),
        declencheur=MANETTE, plages=[(None, -3)], Continuous="true", **fondu(0.6)),
    son("SimVarSounds", "custom_misc_sound_04", "inversion_ext", "Outside", (NP, rapport(NP0)),
        (NP, [(900, None), (1200, -31), (1600, -24), (1925, -20.5)]),
        declencheur=MANETTE, plages=[(None, -3)], Continuous="true", **fondu(0.6), **DEHORS),
    son("SimVarSounds", "custom_misc_sound_05", "pompe_carburant", niveau=-45,
        declencheur=POMPE, plages=[(0.5, None)], Continuous="true", **fondu(0.3), **PRES),
    son("SimVarSounds", "custom_misc_sound_06", "volets_moteur", niveau=-35,
        declencheur=VOLET, plages=[], Continuous="true", ContinuousStopDelay="0.25", **fondu(0.3), **PRES),
    son("SimVarSounds", "custom_misc_sound_07", "train_mouvement", niveau=-33,
        declencheur=TRAIN, plages=[(0.2, 99.8)], Continuous="true", **fondu(0.3), **PRES),
    son("SimVarSounds", "custom_misc_sound_08", "train_verrou", niveau=-29,
        declencheur=TRAIN, plages=[(0.05, 2.5), (97.5, 99.95)], Continuous="false", BreakOnStop="true", **PRES),
]
for indice, nom_porte, numero in ((0, "cabine", 1), (1, "pilote", 3)):
    OUVERTE = ("INTERACTIVE POINT OPEN", "PERCENT OVER 100", indice)
    BUT = ("INTERACTIVE POINT GOAL", "PERCENT OVER 100", indice)
    SONS.append(son("SimVarSounds", "custom_sound_%02d" % numero, "porte_ouverture", niveau=-35, declencheur=OUVERTE,
                    plages=[(0.003, None)], condition=(BUT, (0.5, None)), Continuous="false", BreakOnStop="true",
                    note="Porte " + nom_porte + " : ouverture", **PRES))
    SONS.append(son("SimVarSounds", "custom_sound_%02d" % (numero + 1), "porte_fermeture", niveau=-33, declencheur=OUVERTE,
                    plages=[(0.003, 0.05)], condition=(BUT, (None, 0.5)), Continuous="false", BreakOnStop="true",
                    note="Porte " + nom_porte + " : fermeture", **PRES))

NOTES = {
    "Propeller": "Hélice, moteur en marche : hauteur selon le régime, volume selon le couple",
    "Combustion": "Grondement de la combustion et de l'échappement, selon Ng",
    "JetWhine": "Turbine : jouée tout le temps, elle porte la montée et la descente en régime",
    "NonCombustion": "Moteur éteint : souffle des pales qui ralentissent",
    "Starter": "Démarreur-génératrice, pendant l'état « démarrage »",
    "CombustionStart": "Allumage", "Shutdown": "Extinction",
    "STALL_WARNING": "Décrochage : deux coups et vibreur de manche, sans voix",
    "OVERSPEED_WARNING_SOUND": "Survitesse : trois notes, sans voix",
    "GROUND_ROLL": "Roulement", "LEFT_TOUCHDOWN": "Toucher, roue gauche", "RIGHT_TOUCHDOWN": "Toucher, roue droite",
    "CENTER_TOUCHDOWN": "Toucher, roue avant",
    "custom_misc_sound_01": "Vent relatif, dedans", "custom_misc_sound_02": "Vent relatif, dehors",
    "custom_misc_sound_03": "Inversion, dedans : manette derrière le ralenti",
    "custom_misc_sound_04": "Inversion, dehors",
    "custom_misc_sound_05": "Pompe électrique auxiliaire (Pump.1)",
    "custom_misc_sound_06": "Volets : sans plage, le son joue tant que la valeur change",
    "custom_misc_sound_07": "Train en mouvement", "custom_misc_sound_08": "Verrous du train, à chaque bout de la course",
}
SECTIONS = ["EngineSoundPresets", "MiscellaneousSounds", "GroundSounds", "SimVarSounds"]


# ======================================================================== fabrication
def adoucir(x, plafond=10 ** (-1 / 20)):
    """Arrondit les crêtes rares au-dessus de -1 dBFS. Sert seulement si GAIN_GENERAL_DB est monté."""
    if np.max(np.abs(x)) <= plafond:
        return x
    seuil = 0.6 * plafond
    a = np.abs(x)
    y = np.where(a > seuil, seuil + (plafond - seuil) * np.tanh((a - seuil) / (plafond - seuil)), a) * np.sign(x)
    return y - np.mean(y) * (x != 0)


def calculer():
    """Fabrique chaque wav, règle son niveau et rend les valeurs Output des courbes de volume."""
    fichiers = {}
    for s in SONS:
        fichiers.setdefault(s["fichier"], []).append(s)
    total = 0
    print("%-20s %6s %8s %7s %8s" % ("fichier", "s", "octets", "crête", "LUFS max"))
    for nom, entrees in fichiers.items():
        brut = globals()[nom]()
        if not entrees[0]["unique"]:
            brut = brut - np.mean(brut)
            brut = brut if nom.startswith("alarme") else debut_calme(brut)

        def mesurer(h=1.0):
            return sonie_momentanee_max(brut) if entrees[0]["unique"] else sonie_boucle(brut, h)
        besoins = []                                  # (entrée, n° du point, gain en puissance)
        for e in entrees:
            if e["volume"] is None:
                besoins.append((e, None, 10 ** ((e["niveau"] - mesurer()) / 10)))
                continue
            var, points = e["volume"]
            for i, (v, cible) in enumerate(points):
                if e["regime"]:
                    h = e["regime"](v)
                else:
                    h = np.interp(v, *np.array(e["hauteur"][1], float).T) if e["hauteur"] else 1.0
                g = 0.0 if cible is None else 10 ** ((cible - mesurer(h)) / 10)
                besoins.append((e, i, g))
        fort = max(g for _, _, g in besoins)
        x = brut * np.sqrt(fort) * 10 ** (GAIN_GENERAL_DB / 20)
        x = adoucir(x)
        for e, i, g in besoins:
            if i is not None:
                e.setdefault("sorties", {})[i] = 100.0 * g / fort
        ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        octets = os.path.getsize(os.path.join(SORTIE, nom + ".wav"))
        total += octets
        forts = [p[1] for e in entrees if e["volume"] for p in e["volume"][1] if p[1] is not None]
        print("%-20s %6.2f %8d %6.1f  %7.1f" % (nom, x.size / FE, octets, db(np.max(np.abs(x))),
                                                (max(forts) if forts else entrees[0]["niveau"]) + GAIN_GENERAL_DB))
    print("%d fichiers, %.1f Mo" % (len(fichiers), total / 1e6))
    return set(fichiers)


# ================================================================================ xml
def var(v):
    return 'SimVar="%s" Units="%s" Index="%d"' % v


def nombre(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def plage(bas, haut):
    a = [] if bas is None else ['LowerBound="%s"' % nombre(bas)]
    a += [] if haut is None else ['UpperBound="%s"' % nombre(haut)]
    return "<Range %s/>" % " ".join(a)


def ecrire_xml():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         "<!-- TBM 960 : sons fabriqués par synthèse. Fichier écrit par sons\\src\\faire_sons.py, ne pas le modifier à la main. -->",
         '<SoundInfo Version="1.0">']
    for section in SECTIONS:
        L.append("\t<%s>" % section)
        dernier = None
        for s in [s for s in SONS if s["section"] == section]:
            a = dict(s["attributs"])
            declencheur, plages, cond = a.pop("declencheur", None), a.pop("plages", []), a.pop("condition", None)
            note = a.pop("note", None) or NOTES[s["slot"]]
            if note != dernier:
                L.append("\t\t<!-- %s -->" % note)
                dernier = note
            t = '\t\t<Sound WwiseData="false" WwiseEvent=%s FileName=%s ViewPoint=%s' % (
                quoteattr(s["slot"]), quoteattr(s["fichier"]), quoteattr(s["vue"]))
            if declencheur:
                t += " " + var(declencheur)
            t += "".join(" %s=%s" % (k, quoteattr(v)) for k, v in a.items())
            corps = [plage(*p) for p in plages]
            if cond:
                corps += ["<Requires %s>" % var(cond[0]), "\t" + plage(*cond[1]), "</Requires>"]
            if s["hauteur"]:
                corps += ["<PitchCurve %s>" % var(s["hauteur"][0])]
                corps += ['\t<Point SimValue="%s" Output="%s"/>' % (nombre(v), nombre(h)) for v, h in s["hauteur"][1]]
                corps += ["</PitchCurve>"]
            if s["volume"]:
                direct = s["volume"][0] == COUPLE
                corps += ["<VolumeCurve %s>" % var(COUPLE_DIRECT if direct else s["volume"][0])]
                corps += ['\t<Point SimValue="%s" Output="%s"/>' % (nombre(v * LB_PI if direct else v), nombre(s["sorties"][i]))
                          for i, (v, _) in enumerate(s["volume"][1])]
                corps += ["</VolumeCurve>"]
            L.append(t + ("/>" if not corps else ">"))
            if corps:
                L += ["\t\t\t" + c for c in corps] + ["\t\t</Sound>"]
        L.append("\t</%s>" % section)
    L.append("</SoundInfo>")
    with open(os.path.join(SORTIE, "sound.xml"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(L) + "\n")
    with open(os.path.join(PRESET, "sound.xml"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<SoundInfo Version="1.0" AutoMerge="1">\n</SoundInfo>\n')


def main():
    os.makedirs(SORTIE, exist_ok=True)
    os.makedirs(PRESET, exist_ok=True)
    noms = calculer()
    ecrire_xml()
    for f in os.listdir(SORTIE):                      # un ancien wav qui ne sert plus ne doit pas rester
        if f.endswith(".wav") and f[:-4] not in noms:
            os.remove(os.path.join(SORTIE, f))
            print("retiré :", f)


if __name__ == "__main__":
    main()
