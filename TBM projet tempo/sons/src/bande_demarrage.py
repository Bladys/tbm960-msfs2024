# -*- coding: utf-8 -*-
"""Bande de démarrage de l'utilisateur, coupée pour le jeu (deuxième version, « Sons du 930 »).

Sources, dans l'archive : Mixage/TBM960_Demarrage_et_ralenti.wav (cabine) et Mixage/TBM960_Demarrage_exterieur_reconstitue.wav (dehors),
55 s chacune : démarreur, allumage à 6,8 s, montée, ralenti établi. L'enregistrement d'origine vient d'un vrai TBM 960.
On en fait deux morceaux, comme le prévoit le guide de l'archive : le démarreur, lancé avec le démarreur du jeu, et la montée, lancée à l'allumage.
Le démarreur s'efface juste après l'allumage, que le module HELICE_REGIME donne toujours à 6,8 s. La montée s'efface pendant que l'hélice passe de 900 à 1 110 tr/min :
la boucle de ralenti du jeu prend le relais. Ces fondus sont dans les fichiers, car dans le jeu le volume de la bande suit la vue, cabine ou dehors :
elle continue ainsi quand on change de vue. La cabine garde ses deux voies, une par oreille ; dehors, une seule voie, placée dans l'espace.
"""
import os
import wave

import numpy as np
from scipy.signal import resample_poly

from commun import FE

MIXAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "archive_utilisateur_2412", "TBM930_vers_960", "Mixage")
ALLUMAGE, CROISE, AVANCE = 6.8, 0.20, 0.12     # s : allumage dans la bande ; recouvrement des deux morceaux ; silence de tête, le jeu saute le premier dixième
COUPE = (6.9, 7.7)                             # s : le démarreur s'efface entre ces deux instants
SORTIE_ = [(33.2, 1.0), (34.8, 0.52), (38.8, 0.0)]   # s après l'allumage, puissance : l'hélice y tourne à 900, 1 000 et 1 110 tr/min [mesure dans le jeu]
FIN = 39.0                                     # s : fin de la montée après l'allumage
_cache = {}


def lire(nom):
    if nom not in _cache:
        with wave.open(os.path.join(MIXAGE, nom + ".wav"), "rb") as w:
            assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (2, 2, 48000), nom
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(float) / 32768
        _cache[nom] = resample_poly(x, 147, 160, axis=0)
    return _cache[nom]


def rampe(n):
    return np.sin(np.linspace(0, np.pi / 2, n)) ** 2


def demarreur(x):
    """0 à 6,8 s, puis le dernier morceau (5,3 à 6,7 s) rejoué, raccordé en fondu, le temps de s'effacer."""
    n = lambda s: int(round(s * FE))
    y = x[: n(ALLUMAGE + CROISE)].copy()
    bout, r = x[n(5.3): n(6.7)], n(0.35)
    y = y[: n(6.7)]
    for _ in range(1):
        a = rampe(r)[:, None]
        y = np.vstack([y[:-r], y[-r:] * (1 - a) + bout[:r] * a, bout[r:]])
    y = y[: n(COUPE[1])]
    q = n(COUPE[1]) - n(COUPE[0])
    y[-q:] *= rampe(q)[::-1, None]
    return np.vstack([np.zeros((n(AVANCE), x.shape[1])), y])


def montee(x):
    n = lambda s: int(round(s * FE))
    y = x[n(ALLUMAGE): n(ALLUMAGE + FIN)].copy()
    a = n(CROISE)
    y[:a] *= rampe(a)[:, None]
    y *= np.sqrt(np.interp(np.arange(len(y)) / FE, *np.array(SORTIE_).T))[:, None]
    return np.vstack([np.zeros((n(AVANCE), x.shape[1])), y])


CABINE, DEHORS = "TBM960_Demarrage_et_ralenti", "TBM960_Demarrage_exterieur_reconstitue"
FABRIQUE = {
    "b_dem_int_g": lambda: demarreur(lire(CABINE))[:, 0], "b_dem_int_d": lambda: demarreur(lire(CABINE))[:, 1],
    "b_mon_int_g": lambda: montee(lire(CABINE))[:, 0], "b_mon_int_d": lambda: montee(lire(CABINE))[:, 1],
    "b_dem_ext": lambda: demarreur(lire(DEHORS)).mean(1), "b_mon_ext": lambda: montee(lire(DEHORS)).mean(1),
}
