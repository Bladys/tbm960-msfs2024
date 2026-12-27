# -*- coding: utf-8 -*-
"""Outils de synthèse : boucles sans raccord, coups uniques, bruits de forme donnée, notes."""
import zlib

import numpy as np

from commun import FE

GRAINE = 960
TETE = 0.12                # silence au début des sons uniques : le simulateur saute environ 0,1 s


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


def adoucir(x, plafond=10 ** (-1 / 20)):
    """Arrondit les crêtes rares au-dessus de -1 dBFS. """
    if np.max(np.abs(x)) <= plafond:
        return x
    seuil = 0.6 * plafond
    a = np.abs(x)
    y = np.where(a > seuil, seuil + (plafond - seuil) * np.tanh((a - seuil) / (plafond - seuil)), a) * np.sign(x)
    return y - np.mean(y) * (x != 0)
