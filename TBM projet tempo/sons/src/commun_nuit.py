# -*- coding: utf-8 -*-
"""Outils partagés par faire_sons.py et verifier_sons.py : wav, sonie, lois des courbes.

Rien ici ne vient d'un enregistrement : numpy et le module wave de Python suffisent.
"""
import wave

import numpy as np

FE = 44100                     # échantillons par seconde
HAUTEUR_MIN, HAUTEUR_MAX = 0.5, 2.0   # limites constatées du simulateur (forum officiel, fil 17960)


# ----------------------------------------------------------------------------- wav
def ecrire_wav(chemin, x):
    """Mono 16 bits, 44 100 Hz. Refuse d'écrêter."""
    y = np.round(np.asarray(x) * 32767.0)
    if np.max(np.abs(y)) > 32767:
        raise ValueError("écrêtage dans " + chemin)
    with wave.open(chemin, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FE)
        w.writeframes(y.astype("<i2").tobytes())


def lire_wav(chemin):
    with wave.open(chemin, "rb") as w:
        infos = (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getcomptype())
        brut = w.readframes(w.getnframes())
    return infos, np.frombuffer(brut, "<i2").astype(np.float32) / 32767.0


# --------------------------------------------------------------------------- sonie
def gain_k(f):
    """Gain (amplitude) de la pondération K de l'UIT-R BS.1770, coefficients publiés à 48 kHz."""
    z1 = np.exp(-2j * np.pi * np.asarray(f, float) / 48000.0)
    z2 = z1 * z1
    plateau = (1.53512485958697 - 2.69169618940638 * z1 + 1.19839281085285 * z2) / (
        1 - 1.69065929318241 * z1 + 0.73248077421585 * z2)
    passe_haut = (1 - 2 * z1 + z2) / (1 - 1.99004745483398 * z1 + 0.99007225036621 * z2)
    return np.abs(plateau * passe_haut)


def sonie_boucle(x, hauteur=1.0):
    """Sonie (LUFS) d'une boucle jouée sans fin à la hauteur donnée."""
    n = x.size
    f = np.fft.rfftfreq(n, 1.0 / FE) * hauteur
    p = 2.0 * np.abs(np.fft.rfft(x)) ** 2 / n ** 2
    p[0] = 0.0
    ok = f < FE / 2
    return -0.691 + 10 * np.log10(np.sum(p[ok] * gain_k(f[ok]) ** 2) + 1e-20)


def ponderer_k(x):
    """Signal filtré par la pondération K (phase nulle), pour mesurer la sonie au fil du temps."""
    n = x.size
    return np.fft.irfft(np.fft.rfft(x) * gain_k(np.fft.rfftfreq(n, 1.0 / FE)), n)


def sonie_glissante(xk, fenetre, pas):
    """Sonie par fenêtres glissantes (s) d'un signal déjà pondéré : 0,4 s = momentanée, 3 s = court terme."""
    c = np.concatenate([[0.0], np.cumsum(xk.astype(np.float64) ** 2)])
    m, p = int(fenetre * FE), int(pas * FE)
    i = np.arange(0, xk.size - m + 1, p)
    return (i + m / 2) / FE, -0.691 + 10 * np.log10((c[i + m] - c[i]) / m + 1e-12)


def sonie_momentanee_max(x):
    y = np.concatenate([np.zeros(FE // 2), x, np.zeros(FE // 2)])
    return float(np.max(sonie_glissante(ponderer_k(y), 0.4, 0.01)[1]))


# ------------------------------------------------------------------ lois des courbes
def valeur_courbe(points, v):
    """Interpolation linéaire entre les points, constante au-delà des extrémités."""
    p = np.asarray(points, float)
    return np.interp(v, p[:, 0], p[:, 1])


def gain_volume(sortie, loi="puissance"):
    """Page officielle WaveData : volume linéaire, 50 = -3 dB, 0 = silence, donc amplitude = racine(V / 100)."""
    v = np.clip(np.asarray(sortie, float) / 100.0, 0.0, 1.0)
    return np.sqrt(v) if loi == "puissance" else v


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))
