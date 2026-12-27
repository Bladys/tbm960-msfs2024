# -*- coding: utf-8 -*-
"""Matière tirée des 20 pistes FTSiM+ (usage privé, rien en ligne) : lecture à 44,1 kHz, boucles raccordées, raies de pales portées à cinq pales, étirement qui garde la hauteur.

Les pistes viennent d'hélices à trois pales (raies 1P à 31,5 Hz sous 94,6 Hz : pistes 07, 09, 17, 18) et, pour la 08, quatre pales ou deux.
PALES = 5 : chaque harmonique k du passage de pales est déplacée de k.f0 à k.(5/B).f0, avec ses fluctuations ; tout le reste (souffle, turbine, 1P) reste à sa place.
PALES = 0 : raies laissées comme dans les pistes."""
import os, sys
import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "..", "sons", "src")]
from commun import FE
from mesure_pistes import lire as _lire
PALES = 5; NOTES = {}; _c = {}

def piste(n):
    """Piste entière, deux voies, 44,1 kHz (transformée de Fourier, bouts protégés)."""
    if n not in _c:
        nom, fe, x = _lire(n)
        if fe != FE:
            p = 4800; x = np.vstack([x[p:0:-1], x, x[-2:-2 - p:-1]]); N = len(x); reste = -N % 160; x = np.vstack([x, np.zeros((reste, 2))]); N = len(x); M = N * 147 // 160
            x = np.fft.irfft(np.fft.rfft(x, axis=0)[:M // 2 + 1], M, axis=0) * M / N; x = x[p * 147 // 160:][:int(round((N - reste - 2 * p) * 147 / 160))]
        _c[n] = x
    return _c[n].copy()

def filtre(x, bas=None, haut=None, pente=24):
    """Passe-bande doux, phase nulle, sur une boucle ou un morceau bordé de silence."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / FE), 1e-3); g = np.ones(len(f))
    if bas: g *= 1 / np.sqrt(1 + (bas / f) ** (pente / 3.01))
    if haut: g *= 1 / np.sqrt(1 + (f / haut) ** (pente / 3.01))
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (g[:, None] if x.ndim == 2 else g), len(x), axis=0)

def _croise(a, b, rho):
    n = len(a); t = .5 - .5 * np.cos(np.pi * (np.arange(n) + .5) / n); k = 1 / np.sqrt(t * t + (1 - t) ** 2 + 2 * max(rho, 0) * t * (1 - t)); return ((1 - t) * k)[:, None] * a + (t * k)[:, None] * b

def _colle(a, b, w, jeu):
    """Fin de a croisée avec le début de b ; le point d'entrée dans b est choisi en phase avec les graves."""
    g = lambda x: filtre(np.vstack([np.zeros((2000, 2)), x, np.zeros((2000, 2))]), 35, 500).sum(1)[2000:-2000]
    A, B = g(a[-w - 4000:])[-w:], g(b[:w + jeu + 4000]); c = np.correlate(B[:w + jeu], A, "valid"); E = np.convolve(B[:w + jeu] ** 2, np.ones(w), "valid"); r = c / np.sqrt(E * (A @ A) + 1e-15); d = int(r.argmax())
    return np.vstack([a[:-w], _croise(a[-w:], b[d:d + w], r[d]), b[d + w:]]), float(r[d])

def boucle(*num, w=.30, jeu=.12, coupe=.05):
    """Une boucle sans raccord audible à partir d'une ou plusieurs pistes de même régime, fondu de puissance constante, phase accordée."""
    w, jeu, q = int(w * FE), int(jeu * FE), int(coupe * FE); L = [piste(n)[q:-q] for n in num]; x = L[0]; R = []
    for y in L[1:]: x, r = _colle(x, y, w, jeu); R.append(r)
    m = len(x) // 2; y, r = _colle(x[m:], x[:m], w, jeu); R.append(r); NOTES["-".join("%02d" % n for n in num)] = R     # la couture d'origine est recouverte au milieu, le nouveau bord est une coupe continue
    return y - y.mean(0)

def f0_de(x, vers):
    m = x.sum(1); X = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / FE); s = 0; p = 0
    for k in (1, 2, 3): j = np.abs(f - k * vers) < .012 * k * vers + 1.; q = X[j] * (X[j] > 6 * np.median(X[j])); s += (q * f[j] / k).sum() * 1.; p += q.sum()
    return s / p

def separe(x, f0, K=12, seuil=5.):
    """Boucle -> (raies de pales, reste). Le reste garde sous chaque raie le niveau du bruit voisin : pas de trou."""
    n = len(x); X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(n, 1 / FE); P = (np.abs(X) ** 2).sum(1); H = np.zeros_like(X); df = f[1]; vus = []
    for k in range(1, K + 1):
        larg = min(3.5 + .016 * k * f0, .42 * f0); j = np.where(np.abs(f - k * f0) < larg)[0]; v = np.where((np.abs(f - k * f0) >= larg) & (np.abs(f - k * f0) < larg + 9))[0]
        fond = np.median(P[v]) / np.log(2); L = uniform_filter1d(P[j[0] - 40:j[-1] + 41], max(3, int(1. / df)))[40:-40]; g = np.sqrt(np.clip(1 - fond * 10 ** (seuil / 10 - .2) / np.maximum(L, 1e-30), 0, 1)); g *= np.sqrt(np.cos(np.clip((np.abs(f[j] - k * f0) / larg - .8) / .2, 0, 1) * np.pi / 2))
        H[j] = X[j] * g[:, None]; pic = 10 * np.log10(L.max() / fond)
        if pic > seuil: vus.append((k, round(float(pic))))
    return H, X - H, vus

def cinq_pales(H, n, f0, B, K=12):
    """Déplace chaque harmonique d'un nombre entier de cases : la boucle reste une boucle."""
    if not PALES: return np.fft.irfft(H, n, axis=0)
    f = np.fft.rfftfreq(n, 1 / FE); Y = np.zeros_like(H)
    for k in range(1, K + 1):
        j = np.where(np.abs(f - k * f0) < f0 / 2)[0]; d = int(round(k * f0 * (PALES / B - 1) * n / FE)); Y[j + d] += H[j]
    return np.fft.irfft(Y, n, axis=0)

def creuse(x, centre, larg, db=-12.):
    """Baisse une bande étroite (sifflement de turbine, joué à part selon Ng)."""
    f = np.fft.rfftfreq(len(x), 1 / FE); g = 10 ** (db / 20 * np.clip(1.5 - np.abs(f - centre) / larg, 0, 1)); return np.fft.irfft(np.fft.rfft(x, axis=0) * g[:, None], len(x), axis=0)

def etire(x, tau, u, N=2048, H=512):
    """Lit x à l'instant u(tau) sans changer la hauteur (vocodeur de phase, crêtes verrouillées, même rotation pour les deux voies)."""
    w = np.hanning(N + 1)[:N]; p = N + H; x = np.vstack([np.zeros((p, 2)), x, np.zeros((p + N, 2))]); T = int(tau[-1] * FE); y = np.zeros((T + 2 * N, 2)); nor = np.zeros(T + 2 * N); rot = np.zeros(N // 2 + 1)
    for k in range(0, T // H + 1):
        i = int(np.interp(k * H / FE, tau, u) * FE) + p - N // 2; i = min(max(i, H), len(x) - N); A = np.fft.rfft(x[i:i + N] * w[:, None], axis=0); B = np.fft.rfft(x[i - H:i - H + N] * w[:, None], axis=0); a, b = A.sum(1), B.sum(1); M = np.abs(a)
        if k:
            phi = pre + np.angle(a * np.conj(b)); th = phi - np.angle(a); c = np.where((M[2:-2] >= M[1:-3]) & (M[2:-2] >= M[3:-1]) & (M[2:-2] >= M[:-4]) & (M[2:-2] >= M[4:]))[0] + 2
            if len(c): th = th[c[np.searchsorted((c[1:] + c[:-1]) / 2, np.arange(len(M)))]]
        else: th = np.zeros(len(M))
        pre = np.angle(a) + th; s = np.fft.irfft(A * np.exp(1j * th)[:, None], N, axis=0) * w[:, None]; y[k * H:k * H + N] += s; nor[k * H:k * H + N] += w ** 2
    return (y / np.maximum(nor, .2)[:, None])[N // 2:N // 2 + T]

def varie(x, h):
    """Lit une boucle à la hauteur h(échantillon)."""
    pos = np.concatenate([[0], np.cumsum(h)[:-1]]) % len(x); i = pos.astype(int); r = (pos - i)[:, None]; return x[i] * (1 - r) + x[(i + 1) % len(x)] * r
