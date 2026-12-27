# -*- coding: utf-8 -*-
"""Boucles tirées des captures du TBM 930 de l'utilisateur (archive TBM960_Sons_moteur_MSFS2024.zip du 23/12/2026).

Trois retouches, dans l'ordre : boucle allongée à 12 s (morceaux raccordés en phase, pour que l'oreille n'entende pas la répétition),
couleur rapprochée du vrai TBM 960 (tiers d'octave de films.py, correction partielle et limitée), départ au même instant à gauche et à droite.
L'audio vient du TBM 930 du simulateur : version à garder pour soi, à retirer du paquet avant toute diffusion.
"""
import os
import wave

import numpy as np

import films
from commun import FE, gain_k
from films import C29
from moteur_sons import E_PLEIN, E_RAL, E_ROUL, a_sonie, moyenne, niveau, puissance
from outils_sons import hasard

ARCHIVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "archive_utilisateur_2412", "TBM930_vers_960", "MSFS2024", "common", "sound")
DUREE, FONDU = 12.0, 0.13
PART, LIMITE = 0.7, 9.0                     # part de l'écart corrigée, et correction maximale en dB
E_FINALE, E_CABINE = moyenne("int_approche"), moyenne("int_decollage", "int_montee_vol")
# nom : (fichier de l'archive, régime de la prise, spectre visé)
PRISES = {
    "p_ext_ral": ("tbm960_exterieur_ralenti", 1080.0, E_RAL), "p_ext_mid": ("tbm960_exterieur_intermediaire", 1740.0, moyenne(E_ROUL, E_PLEIN)),
    "p_ext_pui": ("tbm960_exterieur_puissance", 1925.0, E_PLEIN), "p_int_ral": ("tbm960_cockpit_ralenti", 1080.0, moyenne("int_ralenti")),
    "p_int_mid": ("tbm960_cockpit_intermediaire", 1740.0, E_FINALE), "p_int_pui": ("tbm960_cockpit_puissance", 1925.0, E_CABINE),
    "p_int_inv": ("tbm960_cockpit_inversion", 1900.0, "p_int_pui"),       # pas de film d'inversion dedans : même correction que la pleine puissance
}


def lire(nom):
    """Boucle ramenée à 44 100 Hz par transformée de Fourier : elle reste sans raccord."""
    with wave.open(os.path.join(ARCHIVE, nom + ".wav"), "rb") as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (2, 2, 48000), nom
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(float) / 32768
    n, m = len(x), int(round(len(x) * FE / 48000))
    X = np.fft.rfft(x - x.mean(0), axis=0)[: m // 2 + 1]
    if m % 2 == 0:
        X[-1] = 0
    return np.fft.irfft(X, m, axis=0) * m / n


def bandes(x):
    """Niveau par tiers d'octave, puissance des deux voies réunies, ramené à 0 LUFS."""
    P = (2 * np.abs(np.fft.rfft(x, axis=0)) ** 2 / len(x) ** 2).sum(1)
    f = np.fft.rfftfreq(len(x), 1 / FE)
    return a_sonie(niveau([P[(f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))].sum() for c in C29]))


def allonger(nom, x):
    """Enchaîne des morceaux de la boucle, choisis là où les ondes se superposent le mieux, et revient au départ."""
    n, w, r = len(x), int(FONDU * FE), hasard(nom)
    m = x.sum(1)
    F = np.fft.rfft(m)
    f = np.fft.rfftfreq(n, 1 / FE)
    grave = np.fft.irfft(F * (f < 1500) * np.minimum(1, (np.maximum(f, 1) / 60) ** 1), n)      # les raies de l'hélice décident du raccord
    E = np.convolve(np.concatenate([grave, grave[:w]]) ** 2, np.ones(w), "valid")[:n]

    def ressemblance(i):
        """Corrélation du morceau qui commence en i avec tous les autres."""
        g = np.take(grave, np.arange(i, i + w), mode="wrap")
        c = np.fft.irfft(np.fft.rfft(grave) * np.conj(np.fft.rfft(np.concatenate([g, np.zeros(n - w)]))), n)
        return c / np.sqrt(E * np.sum(g ** 2) + 1e-12)

    def raccorder(sortie, ici, vers, rho):
        t = 0.5 - 0.5 * np.cos(np.pi * (np.arange(w) + 0.5) / w)
        a, b = 1 - t, t
        k = 1 / np.sqrt(a * a + b * b + 2 * max(rho, 0) * a * b)
        sortie.append(((a * k)[:, None] * np.take(x, np.arange(ici, ici + w), axis=0, mode="wrap") + (b * k)[:, None] * np.take(x, np.arange(vers, vers + w), axis=0, mode="wrap")))

    debut = int(r.integers(n))
    ici, sortie, total, notes = debut, [], 0, []
    while True:
        d = int(r.uniform(1.1, 1.9) * FE)
        reste = int(DUREE * FE) - total
        if reste < 2.6 * FE:                                                    # dernier morceau : retour exact au départ
            c = ressemblance(debut - w)
            j = np.arange(int(1.0 * FE), int(2.6 * FE))
            q = c[(ici + j) % n]
            d = int(j[np.argmax(q)])
            sortie.append(np.take(x, np.arange(ici, ici + d), axis=0, mode="wrap"))
            raccorder(sortie, ici + d, debut - w, float(q.max()))
            notes.append(float(q.max()))
            break
        sortie.append(np.take(x, np.arange(ici, ici + d), axis=0, mode="wrap"))
        c = ressemblance(ici + d)
        loin = np.abs((np.arange(n) - (ici + d) + n // 2) % n - n // 2) > 0.35 * FE
        c = np.where(loin, c, -1)
        bons = [i for i in np.argsort(-c)[:4000]]
        choix = []
        for i in bons:                                                          # quatre endroits différents parmi les meilleurs
            if all(abs((i - q + n // 2) % n - n // 2) > 0.05 * FE for q in choix):
                choix.append(int(i))
            if len(choix) == 4:
                break
        i = choix[int(r.integers(len(choix)))]
        raccorder(sortie, ici + d, i, float(c[i]))
        notes.append(float(c[i]))
        total += d + w
        ici = i + w
    y = np.concatenate(sortie)
    return y, notes


def correction(x, cible, part=PART, limite=LIMITE):
    e = a_sonie(cible) - bandes(x)
    q = np.concatenate([e[:1], e, e[-1:]])
    return part * np.clip(0.25 * q[:-2] + 0.5 * q[1:-1] + 0.25 * q[2:], -limite / part, limite / part)


def colorer(x, gain):
    f = np.fft.rfftfreq(len(x), 1 / FE)
    g = np.interp(np.log2(np.maximum(f, 1)), np.log2(C29), gain)
    g = np.where(f < 22, -24.0, g)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * 10 ** (g / 20)[:, None], len(x), axis=0)


_FAIT = {}


def prise(nom):
    """Boucle finie, deux voies (dehors : une seule)."""
    if nom in _FAIT:
        return _FAIT[nom][0]
    fichier, _, cible = PRISES[nom]
    brut = lire(fichier)
    y, notes = allonger(nom, brut)
    if isinstance(cible, str):
        prise(cible)
        gain = _FAIT[cible][1]
    else:
        gain = correction(y, np.asarray(cible, float) + (films.aigus(C29) if "_ext" in nom else 0))
    z = colorer(y, gain)
    if "_ext" in nom:
        z = z.mean(1, keepdims=True)
    m = z.sum(1)                                                                 # départ commun aux deux voies, là où la somme est la plus calme
    c = np.convolve(np.concatenate([m[-441:], m, m[:441]]) ** 2, np.ones(883), "valid")
    z = np.roll(z, -int(np.argmin(c)), axis=0)
    _FAIT[nom] = (z, gain, notes, bandes(brut), bandes(z))
    return z


def voie(nom, i):
    return lambda: prise(nom)[:, i].copy()


FABRIQUE = {}
for _n in PRISES:
    if "_ext" in _n:
        FABRIQUE[_n] = voie(_n, 0)
    else:
        FABRIQUE[_n + "_g"], FABRIQUE[_n + "_d"] = voie(_n, 0), voie(_n, 1)


if __name__ == "__main__":
    print("%-10s | %s" % ("Hz", " ".join("%4d" % round(c) for c in C29)))
    for n in PRISES:
        z = prise(n)
        _, g, notes, avant, apres = _FAIT[n]
        print("%-10s | %s   %.1f s, raccords %s" % (n, " ".join("%4.0f" % v for v in avant), len(z) / FE, " ".join("%.2f" % v for v in notes)))
        print("%-10s | %s" % (" correction", " ".join("%4.0f" % v for v in g)))
        if not isinstance(PRISES[n][2], str):
            c = a_sonie(np.asarray(PRISES[n][2], float) + (films.aigus(C29) if "_ext" in n else 0))
            k = slice(4, 25)
            print("%-10s | %s   écart au film %.1f -> %.1f dB" % (" film", " ".join("%4.0f" % v for v in c), np.mean(np.abs(avant - c)[k]), np.mean(np.abs(apres - c)[k])))
