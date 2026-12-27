# -*- coding: utf-8 -*-
"""Moteur et hélice du TBM 960, fabriqués à partir des mesures de films.py.

Chaque boucle dure 10 s et reçoit : un bruit dont les 29 bandes suivent le film (moins la part des autres couches),
des raies à leur vraie place (passage des pales, multiples du régime Ng) et, pour l'hélice, le découpage du bruit par les cinq pales.
"""
import numpy as np

from commun import FE, gain_k
import films
from films import C29, inversion_ext, tiers
from outils_sons import TETE, Boucle, Coup, hasard

DUREE = 10.0
PALES = 5
NG100 = 37468.0 / 60.0                     # générateur de gaz à 100 %, tours par seconde
NP_SOL, NP_VOL, NP_LIBRE = 1074.0, 1926.0, 300.0      # tr/min de fabrication : nombre entier de tours en 10 s
NG_TURB, NG_DEM, NG_ECH = 52.0, 15.0, 60.0             # % de Ng de fabrication
BANDE = 2 ** (1 / 6) - 2 ** (-1 / 6)


# ------------------------------------------------------------------- calculs sur les bandes
def puissance(L):
    return 10 ** (np.asarray(L, float) / 10)


def niveau(p):
    return 10 * np.log10(np.maximum(p, 1e-14))


def sonie_bandes(L):
    """Sonie (LUFS) d'un spectre par tiers d'octave, une seule voie."""
    return -0.691 + niveau(np.sum(puissance(L) * gain_k(C29) ** 2))


def a_sonie(L, lufs=0.0):
    return np.asarray(L, float) + lufs - sonie_bandes(L)


def moyenne(*films, poids=None):
    """Moyenne de plusieurs films, chacun ramené à la même sonie."""
    P = np.array([puissance(a_sonie(tiers(f) if isinstance(f, str) else f)) for f in films])
    return a_sonie(niveau(np.average(P, axis=0, weights=poids)))


def lisser(L, fois=1):
    """Moyenne 1-2-1 des bandes voisines : ôte la couleur d'une prise de son particulière."""
    p = puissance(L)
    for _ in range(fois):
        q = np.concatenate([p[:1], p, p[-1:]])
        p = 0.25 * q[:-2] + 0.5 * q[1:-1] + 0.25 * q[2:]
    return niveau(p)


def part(points):
    """Part (0 à 1) selon la fréquence : [(Hz, part)]."""
    return np.interp(np.log2(C29), np.log2([p[0] for p in points]), [p[1] for p in points])


def avec_part(L, p):
    return np.asarray(L, float) + 10 * np.log10(np.maximum(p, 1e-6))


# --------------------------------------------------------------------------- fabrication
def bruit_bandes(b, L):
    """Bruit dont chaque tiers d'octave a le niveau L (dB)."""
    lx = np.log2(C29)
    f = np.maximum(b.f, 0.5)
    n = np.interp(np.log2(f), lx, L) - 24 * np.maximum(lx[0] - np.log2(f), 0) - 30 * np.maximum(np.log2(f) - lx[-1], 0)
    amp = np.sqrt(puissance(n) / (f * BANDE))                # racine de la puissance par hertz
    S = (b.rng.standard_normal(b.f.size) + 1j * b.rng.standard_normal(b.f.size)) * amp
    S[0] = 0
    if b.n % 2 == 0:
        S[-1] = 0
    return np.fft.irfft(S, b.n) * np.sqrt(FE * b.n) / 2


def harmoniques(b, liste, flou=0.2, trouble=0.2, phase=0.6):
    """Raies : (Hz, dB efficaces). trouble : part d'énergie étalée autour de la raie (largeur flou, Hz), qui la fait vivre."""
    S = np.zeros(b.n // 2 + 1, complex)
    for f, a in liste:
        k = int(round(f * b.duree))
        A = np.sqrt(2) * 10 ** (a / 20)
        S[k] += A * np.exp(1j * phase * b.rng.standard_normal())
        if trouble:
            m = max(2, int(round(3 * flou * b.duree)))
            dk = np.arange(-m, m + 1)
            dk = dk[(dk != 0) & (k + dk > 0)]
            g = (b.rng.standard_normal(dk.size) + 1j * b.rng.standard_normal(dk.size)) * np.exp(-0.5 * (dk / (flou * b.duree)) ** 2)
            S[k + dk] += g * A * trouble / np.sqrt(np.sum(np.abs(g) ** 2))
    return np.fft.irfft(S * b.n / 2, b.n)


def decoupe(b, tour, creux, raideur=9.0, inegal=0.12):
    """Passage des cinq pales : une bosse par pale, chacune un peu différente. Valeur efficace 1."""
    t = np.arange(b.n) / b.n * round(tour * b.duree)
    e = np.zeros(b.n)
    for p in range(PALES):
        e += (1 + inegal * b.rng.standard_normal()) * np.exp(raideur * (np.cos(2 * np.pi * (t - p / PALES)) - 1))
    e = (1 - creux) + creux * e / np.mean(e)
    return e / np.sqrt(np.mean(e ** 2))


def boucle(nom, spectre, raies=(), tour=None, creux=0.0, flou=0.2, trouble=0.2, vie=(0.1, 1.2, 0.5), phase=0.6, raideur=9.0, fmax=None):
    """spectre : niveau total voulu par bande. Les raies y sont comprises : on retire leur puissance du bruit."""
    b = Boucle(nom, DUREE)
    if "_ext" in nom:                             # le jeu étouffe les aigus dehors : on les donne en plus
        spectre = np.asarray(spectre, float) + films.aigus(C29)
        raies = [(f, a + float(films.aigus(f))) for f, a in raies]
    p = puissance(spectre)
    reste = p.copy()
    for f, a in raies:
        i = int(np.argmin(np.abs(np.log2(C29 / f))))
        reste[i] -= puissance(a) * (1 + trouble ** 2)
    reste = np.maximum(reste, p * 0.12)
    x = bruit_bandes(b, niveau(reste)) * b.lent(*vie)
    if tour:
        x = x * decoupe(b, tour, creux, raideur)
    if len(raies):
        x = x + harmoniques(b, raies, flou, trouble, phase) * b.lent(0.1, 0.7, 0.25)
    return x


def raies_pales(regime, liste, base):
    """liste : (rang de l'harmonique de passage de pale, dB). Les rangs non entiers sont des multiples du tour d'arbre."""
    return [(round(regime / 60 * PALES * k * DUREE) / DUREE, base + a) for k, a in liste]


def raies_ng(ng, liste, base):
    return [(round(ng / 100 * NG100 * k * DUREE) / DUREE, base + a) for k, a in liste]


# =========================================================================== dehors
# spectres de référence, ramenés à la même sonie
E_RAL = lisser(moyenne("ext_ralenti_1", "ext_ralenti_2"))
E_PLEIN = moyenne("ext_decollage_1", "ext_decollage_2", poids=[0.6, 0.4])
E_ROUL = lisser(moyenne("ext_roulage", "ext_ralenti_2"))
P_RAL = {"helice": part([(100, 0.80), (300, 0.62), (900, 0.50), (1800, 0.30), (3500, 0.18), (6000, 0.06)]),
         "echap": part([(100, 0.20), (300, 0.36), (900, 0.42), (1800, 0.36), (3500, 0.20), (6000, 0.12)])}
P_RAL["turbine"] = 1 - P_RAL["helice"] - P_RAL["echap"]
P_PLEIN = {"helice": part([(100, 0.65), (160, 0.94), (250, 0.62), (900, 0.52), (1800, 0.45), (3500, 0.34), (6000, 0.18)]),
           "echap": part([(100, 0.35), (160, 0.06), (250, 0.37), (900, 0.43), (1800, 0.40), (3500, 0.30), (6000, 0.18)])}
P_PLEIN["turbine"] = 1 - P_PLEIN["helice"] - P_PLEIN["echap"]
# ce que la flamme ajoute quand elle prend : après moins avant
FLAMME = niveau(np.maximum(puissance(tiers("ext_allumage")) - puissance(tiers("ext_demarreur")), puissance(tiers("ext_allumage")) * 0.2))
E_ECHAP = lisser(moyenne(FLAMME, avec_part(E_RAL, P_RAL["echap"]), avec_part(E_PLEIN, P_PLEIN["echap"]), poids=[0.4, 0.3, 0.3]))


def hel_ext_ral():
    """Hélice au ralenti et au roulage. Raies du film uPAzKxq-JRY : -24 -32 -42 -36 -44 -45 -41 -45 dB pour 89 Hz et ses multiples."""
    L = avec_part(E_RAL, P_RAL["helice"])
    h1 = E_RAL[6] - 1.0
    return boucle("hel_ext_ral", L, raies_pales(NP_SOL, [(1, 0), (2, -8), (3, -14), (4, -12), (5, -19), (6, -21), (7, -18), (8, -21), (0.4, -24), (1.2, -20)], h1),
                  tour=NP_SOL / 60, creux=0.75, flou=0.35, trouble=0.35, vie=(0.1, 1.6, 0.9))


def hel_ext_reg():
    """Hélice à 1 925 tr/min, sans charge : pales qui claquent dans l'air, raie principale modérée."""
    L = avec_part(E_ROUL, np.minimum(P_RAL["helice"] * 1.15, 1))
    h1 = np.max(L) + 1.0
    return boucle("hel_ext_reg", L, raies_pales(NP_VOL, [(1, 0), (2, -6), (3, -9), (4, -12), (5, -15), (6, -18), (7, -20), (8, -22), (0.6, -20), (1.4, -22)], h1),
                  tour=NP_VOL / 60, creux=0.6, flou=0.5, trouble=0.4, vie=(0.1, 1.6, 0.9))


def hel_ext_cha():
    """Hélice chargée : la raie de passage des pales domine, comme au décollage dans les deux films."""
    L = avec_part(E_PLEIN, P_PLEIN["helice"])
    h1 = E_PLEIN[8] - 0.5
    return boucle("hel_ext_cha", L, raies_pales(NP_VOL, [(1, 0), (2, -11), (3, -12), (4, -15), (5, -17), (6, -19), (7, -21), (8, -23), (9, -25), (10, -27), (0.2, -16),
                                                          (0.8, -20), (1.2, -20), (1.8, -24)], h1),
                  tour=NP_VOL / 60, creux=0.55, flou=0.45, trouble=0.35, vie=(0.1, 1.4, 0.8))


def ech_ext():
    """Souffle de la flamme et de l'échappement."""
    return boucle("ech_ext", E_ECHAP, vie=(0.3, 9.0, 0.9))


def flam_ext():
    """Sifflement de la flamme pendant la mise en route : bosses à 1 000 Hz et vers 5 500 Hz, du premier souffle au ralenti (film EWF39ZMLvEw)."""
    L = lisser(tiers("ext_montee")) + 10 * np.log10(part([(300, 0.02), (600, 0.15), (900, 0.7), (1400, 0.5), (3000, 0.6), (4500, 0.95)]))
    return boucle("flam_ext", L, vie=(0.4, 9.0, 1.0))


def tur_ext():
    """Sifflement du compresseur : raies à 16 et 20 fois le régime Ng, et souffle aigu de l'entrée d'air."""
    L = lisser(np.asarray(tiers("ext_drapeau"), float)) + 10 * np.log10(part([(400, 0.02), (900, 0.10), (1800, 0.35), (3000, 0.7), (4500, 0.95)]))
    r = raies_ng(NG_TURB, [(16, -1), (20, 2), (1, -20), (2, -24), (9.64, -12), (32, -14), (40, -13), (8, -18)], -30.0)
    return boucle("tur_ext", L, r, flou=1.6, trouble=0.8, vie=(0.3, 4.0, 0.5))


def dem_ext():
    """Démarreur-générateur : raie à 9,64 fois Ng (497 puis 1 118 Hz sur le film), étages du compresseur à 32 et 40 fois."""
    L = lisser(tiers("ext_demarreur"))
    r = raies_ng(NG_DEM, [(9.64, 0), (19.28, -8), (28.9, -14), (32, -3), (40, -4), (16, -12), (20, -11), (1, -16), (2, -18), (4.82, -12)], -38.5)
    return boucle("dem_ext", L, r, flou=0.8, trouble=0.5, vie=(0.4, 6.0, 0.6))


def hel_lib_ext():
    """Hélice qui tourne lentement : un souffle par pale."""
    L = np.interp(np.log2(C29), np.log2([40, 90, 180, 360, 720, 1400, 3000, 8000]), [-25, -6, 0, 0, -4, -10, -20, -40])
    return boucle("hel_lib_ext", L, tour=NP_LIBRE / 60, creux=0.9, vie=(0.2, 2.0, 0.6), raideur=14.0)


def inv_ext():
    """Inversion : rugissement large de 700 à 2 800 Hz, haché par les pales (film 9Vs2rvCalgY)."""
    return boucle("inv_ext", inversion_ext(), raies_pales(NP_VOL, [(1, -6), (2, -10), (3, -12), (4, -14)], np.max(inversion_ext())),
                  tour=NP_VOL / 60, creux=0.7, flou=1.2, trouble=0.8, vie=(0.4, 6.0, 1.5))


def etincelles(nom, profil, grave):
    """Une étincelle toutes les 0,28 s environ (film EWF39ZMLvEw : 1,51 1,81 2,09 2,38 2,64 2,92 s...)."""
    b = Boucle(nom, DUREE)
    x = np.zeros(b.n)
    n = 36
    for i in range(n):
        t0 = (i + 0.5) * DUREE / n + 0.006 * b.rng.standard_normal()
        m = int(0.05 * FE)
        k0 = int(t0 * FE)
        t = np.arange(m) / FE
        g = b.rng.standard_normal(m)
        S = np.fft.rfft(g, 2 * m)
        f = np.fft.rfftfreq(2 * m, 1 / FE)
        S *= 10 ** (np.interp(np.log2(np.maximum(f, 30)), np.log2([p[0] for p in profil]), [p[1] for p in profil]) / 20)
        c = np.fft.irfft(S)[:m]
        c = c / np.sqrt(np.mean(c ** 2)) * np.exp(-t / 0.0035) * (1 - np.exp(-t / 0.0002))
        c += grave * np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.006)
        x[(k0 + np.arange(m)) % b.n] += c * 10 ** (1.2 * b.rng.standard_normal() / 20)
    return x


def etin_ext():
    return etincelles("etin_ext", [(200, -30), (900, -14), (2000, -3), (4500, 0), (9000, -2), (15000, -9), (20000, -30)], 0.25)


def souffle_allumage(nom, grave, aigu):
    """La flamme prend : bouffée grave en 0,2 s, puis le souffle continu prend le relais."""
    c = Coup(nom, 2.4)
    c.souffle(0.0, 0.07, 0.42, grave, 0)
    c.souffle(0.03, 0.12, 0.33, aigu, -6)
    return c.fin()


def allum_ext():
    return souffle_allumage("allum_ext", [(25, -30), (45, -6), (90, 0), (180, 0), (360, -3), (1000, -12), (4000, -34)],
                            [(150, -20), (350, 0), (900, 1), (2000, -3), (5000, -10), (9000, -30)])


# =========================================================================== dedans
I_RAL = lisser(moyenne("int_ralenti"))
I_PLEIN = moyenne("int_decollage", "int_montee_vol")
I_REG = lisser(moyenne("int_roulage", "int_approche"))
Q_RAL = {"helice": part([(60, 0.45), (110, 0.62), (300, 0.50), (900, 0.42), (2000, 0.35), (5000, 0.2)]),
         "gronde": part([(60, 0.53), (110, 0.36), (300, 0.40), (900, 0.33), (2000, 0.25), (5000, 0.2)])}
Q_RAL["turbine"] = 1 - Q_RAL["helice"] - Q_RAL["gronde"]
Q_PLEIN = {"helice": part([(60, 0.70), (160, 0.85), (320, 0.85), (900, 0.62), (2000, 0.55), (5000, 0.5)]),
           "gronde": part([(60, 0.30), (160, 0.14), (320, 0.13), (900, 0.30), (2000, 0.30), (5000, 0.3)])}
I_GRONDE = lisser(moyenne(avec_part(I_RAL, Q_RAL["gronde"]), avec_part(I_PLEIN, Q_PLEIN["gronde"]), avec_part(tiers("int_drapeau"), Q_RAL["gronde"])))


def hel_int_ral():
    L = avec_part(I_RAL, Q_RAL["helice"])
    return boucle("hel_int_ral", L, raies_pales(NP_SOL, [(1, 0), (2, -2), (3, -6), (4, -6), (5, -9), (6, -12), (7, -16), (0.2, -6), (0.4, -9), (0.6, -14), (0.8, -12), (1.2, -10), (1.6, -14)], I_RAL[6] - 2),
                  tour=NP_SOL / 60, creux=0.55, flou=0.12, trouble=0.18, vie=(0.1, 0.8, 0.45))


def hel_int_reg():
    L = avec_part(I_REG, part([(60, 0.7), (160, 0.85), (900, 0.6), (3000, 0.5)]))
    return boucle("hel_int_reg", L, raies_pales(NP_VOL, [(1, 0), (2, -6), (3, -10), (4, -13), (5, -17), (0.2, -9), (0.4, -14), (0.6, -16), (0.8, -13), (1.2, -13), (1.6, -18)], I_REG[8] - 1),
                  tour=NP_VOL / 60, creux=0.45, flou=0.12, trouble=0.18, vie=(0.1, 0.8, 0.4))


def hel_int_cha():
    """Plein couple en cabine : 32 Hz (tour d'arbre), 160 Hz (pales) et surtout la bande de 315 Hz, la plus forte du film Gt0LAkOTWjw."""
    L = avec_part(I_PLEIN, Q_PLEIN["helice"])
    return boucle("hel_int_cha", L, raies_pales(NP_VOL, [(2, 0), (1, -1.5), (3, -9), (4, -12), (5, -16), (6, -19), (0.2, -7), (0.4, -14), (0.6, -16), (0.8, -11), (1.2, -11), (1.4, -15), (1.6, -13),
                                                          (1.8, -12), (2.2, -11), (2.4, -15), (2.6, -17)], I_PLEIN[11] - 2.5),
                  tour=NP_VOL / 60, creux=0.45, flou=0.10, trouble=0.15, vie=(0.1, 0.9, 0.35))


def gron_int_g():
    """Grondement du moteur à travers la cloison ; un bruit différent pour chaque oreille."""
    return boucle("gron_int_g", I_GRONDE, vie=(0.3, 6.0, 0.7))


def gron_int_d():
    return boucle("gron_int_d", I_GRONDE, vie=(0.3, 6.0, 0.7))


def tur_int():
    """Sifflement du générateur de gaz en cabine : 3, 5, 8, 16 et 20 fois le régime Ng (film osIajZtQKF4)."""
    L = lisser(tiers("int_drapeau")) + 10 * np.log10(part([(300, 0.03), (700, 0.12), (1500, 0.4), (3000, 0.7), (5000, 0.8)])) - 3
    r = raies_ng(NG_TURB, [(3, 0), (5, -7), (8, -17), (16, -24), (20, -28), (1, -9), (2, -8), (6, -16), (9.64, -18)], -46.0)
    return boucle("tur_int", L, r, flou=0.5, trouble=0.4, vie=(0.2, 3.0, 0.4))


def dem_int():
    L = niveau(np.maximum(puissance(lisser(tiers("int_demarreur"))) - 0.75 * puissance(lisser(tiers("int_ventilation"))), puissance(tiers("int_demarreur")) * 0.15))
    r = raies_ng(NG_DEM, [(9.64, 0), (19.28, -10), (28.9, -18), (4.82, -9), (1, -7), (2, -8), (3, -12), (32, -16), (40, -20)], -45.5)
    return boucle("dem_int", L, r, flou=0.6, trouble=0.45, vie=(0.4, 5.0, 0.6))


def hel_lib_int():
    L = np.interp(np.log2(C29), np.log2([30, 60, 120, 240, 480, 960, 2000, 6000]), [-22, -6, 0, -2, -8, -18, -30, -55])
    return boucle("hel_lib_int", L, tour=NP_LIBRE / 60, creux=0.8, vie=(0.2, 2.0, 0.6), raideur=12.0)


def inv_int():
    L = inversion_ext() - np.interp(np.log2(C29), np.log2([30, 125, 500, 1000, 2000, 4000, 8000]), [-4, 0, 6, 11, 18, 26, 36])
    return boucle("inv_int", L, raies_pales(NP_VOL, [(1, -3), (2, -5), (3, -10), (4, -14), (0.2, -8), (0.6, -14), (0.8, -12), (1.2, -12)], np.max(L)),
                  tour=NP_VOL / 60, creux=0.65, flou=0.9, trouble=0.7, vie=(0.4, 6.0, 1.6))


def etin_int():
    return etincelles("etin_int", [(150, -20), (500, -4), (1200, 0), (2500, -4), (5000, -14), (10000, -30)], 0.5)


def allum_int():
    return souffle_allumage("allum_int", [(25, -28), (45, -3), (90, 0), (180, -4), (360, -12), (1000, -28)], [(80, -20), (200, 0), (400, -4), (800, -12), (2500, -36)])


def ventilo_int():
    """Ventilation de l'avionique : ventilateur à 101,2 tours par seconde, raies relevées sur le film osIajZtQKF4."""
    r = [(101.2, -53), (404.8, -62), (809.6, -55), (1012.0, -55), (1113.2, -58), (1214.4, -48), (1416.8, -58), (1619.2, -59), (2024.0, -55), (2428.8, -53), (3643.2, -67),
         (4857.6, -69), (5262.4, -70)]
    return boucle("ventilo_int", lisser(tiers("int_ventilation")), r, flou=0.25, trouble=0.25, vie=(0.1, 1.0, 0.25))


FABRIQUE = {n: globals()[n] for n in ("hel_ext_ral hel_ext_reg hel_ext_cha ech_ext flam_ext tur_ext dem_ext hel_lib_ext inv_ext etin_ext allum_ext "
                                      "hel_int_ral hel_int_reg hel_int_cha gron_int_g gron_int_d tur_int dem_int hel_lib_int inv_int etin_int allum_int ventilo_int").split()}
