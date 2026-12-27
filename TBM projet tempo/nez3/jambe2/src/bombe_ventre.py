# -*- coding: utf-8 -*-
"""Arrondi du ventre du capot inferieur, entre l'avant du capot et le fuselage (repere H, pouces).

Les tables de cotes_moteur.py donnent la largeur, le dessus et le dessous du capot ; entre les deux, la forme du ventre etait trop plate. Sur la photo de face d'un TBM 960 de 2024, camera recalee sur la jambe,
les ouies (stations relevees de cote), le joint du fuselage et l'horizon, le milieu descend un peu plus bas et les bords remontent davantage [P] ; precision d'environ 5 mm.
La hauteur ne change pas a |x| = 6,5 in : c'est la ligne des charnieres des trappes, donc le mecanisme du train n'en depend pas.
  delta(x, s) : deplacement vertical de la peau ; applique(objets, PC) : deplace les pieces construites, a pleine valeur jusqu'a 2 in de la peau, plus rien a 7 in."""
import numpy as np

_X = (-20.0, -18.0, -15.0, -12.0, -9.0, -6.5, -3.0, 0.0, 3.0, 6.5, 9.0, 12.0, 15.0, 18.0, 20.0); _H = (0, .05, .40, .48, .23, 0, -.25, -.33, -.25, 0, .23, .48, .40, .05, 0)
_S = (20.0, 36.0, 54.0, 58.0, 64.0, 69.4); _A = (0, 1, 1, .85, .45, 0)


def _lisse(xs, ys):
    """Interpolation cubique monotone (Fritsch-Carlson), tangentes nulles aux bouts."""
    x, y = np.array(xs, float), np.array(ys, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])

    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, q, side="right") - 1, 0, len(x) - 2); t = (q - x[i]) / h[i]
        return (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]
    return f


_h, _a = _lisse(_X, _H), _lisse(_S, _A)


def delta(x, s):
    """Hauteur ajoutee a la peau du ventre, en pouces, a l'abscisse x et a la station s (distance derriere le cone)."""
    return _h(x) * _a(s)


def applique(objets, PC, a_s=-3.85, plein=2.0, rien=7.0):
    """Deplace les sommets des objets Blender (metres ; X = x, Y = -a, Z = y) proches du ventre. Rend {nom : deplacement maximal en pouces}."""
    pas = .5; Sg = np.arange(_S[0], _S[-1] + pas, pas); Xg = np.arange(0, 20.01, pas); Y = np.array([[PC.y_bas(x, s) for x in Xg] for s in Sg]); R = {}
    for o in objets:
        me = o.data; n = len(me.vertices)
        if not n: continue
        c = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", c); P = c.reshape(-1, 3).astype(float) / .0254; x, s, y = P[:, 0], a_s + P[:, 1], P[:, 2]
        k = (np.abs(x) < 20) & (s > _S[0]) & (s < _S[-1])
        if not k.any(): continue
        u, v = np.abs(x[k]) / pas, (s[k] - Sg[0]) / pas; i, j = np.minimum(v.astype(int), len(Sg) - 2), np.minimum(u.astype(int), len(Xg) - 2); v, u = v - i, u - j
        fond = (Y[i, j] * (1 - u) + Y[i, j + 1] * u) * (1 - v) + (Y[i + 1, j] * (1 - u) + Y[i + 1, j + 1] * u) * v; t = np.clip((y[k] - fond - plein) / (rien - plein), 0, 1); w = 1 - t * t * (3 - 2 * t)
        d = delta(x[k], s[k]) * w
        if np.abs(d).max() < 1e-4: continue
        y2 = y.copy(); y2[k] += d; P[:, 2] = y2; me.vertices.foreach_set("co", (P * .0254).astype(np.float32).ravel()); me.update(); R[o.name] = float(np.abs(d).max())
    return R
