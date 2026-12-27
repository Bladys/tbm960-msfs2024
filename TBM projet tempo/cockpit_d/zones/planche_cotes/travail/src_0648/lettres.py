# -*- coding: utf-8 -*-
"""lettres.py : mots lumineux des poussoirs carres (OFF, ON, AUTO, MAN, MICRO, MASK, NORM, DUMP), decoupes dans la maille.
Sur les photos A et D, le mot s'allume seul, sans cartouche noir autour : lettres hautes de 4,3 mm, larges de 1,85, trait de 0,6, ecart de 0,36 (AUTO 8,2 mm, ON 4,3, MICRO 9,9, NORM 8,9).
Que des quadrilateres, aucun recouvrement."""
import math
from geo import Piece
H, W, E, G_ = 4.3, 1.85, .62, .36


def arcs(P, r, k=2):
    """Suite de points dont chaque coin interieur est arrondi au rayon r (k cotes par quart de tour)."""
    o = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u = [(a[i] - b[i]) / math.dist(a, b) for i in (0, 1)]; w = [(c[i] - b[i]) / math.dist(c, b) for i in (0, 1)]; m = [b[i] + r * (u[i] + w[i]) for i in (0, 1)]
        for j in range(k + 1):
            t = math.pi / 2 * j / k; o.append(tuple(m[i] - r * (w[i] * math.cos(t) + u[i] * math.sin(t)) for i in (0, 1)))
    return o + [P[-1]]


def ruban(P, e=E):
    """Bande de largeur e autour de la ligne P, onglets aux coins."""
    n = len(P); N = []
    for i in range(n):
        d = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if 0 <= a and b < n: l = math.dist(P[a], P[b]); d.append((-(P[b][1] - P[a][1]) / l, (P[b][0] - P[a][0]) / l))
        s = (sum(q[0] for q in d), sum(q[1] for q in d)); c = 2.0 / (s[0] ** 2 + s[1] ** 2) if len(d) == 2 else 1.0; N.append((s[0] * c, s[1] * c))
    g = [(p[0] + q[0] * e / 2, p[1] + q[1] * e / 2) for p, q in zip(P, N)]; d = [(p[0] - q[0] * e / 2, p[1] - q[1] * e / 2) for p, q in zip(P, N)]
    return [(d[i], d[i + 1], g[i + 1], g[i]) for i in range(n - 1)]


def tige(x0, x1, Y): return [((x0, a), (x1, a), (x1, b), (x0, b)) for a, b in zip(Y, Y[1:])]
def boite(x0, x1, y0, y1): return [((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
def miroir(Q, w): return [tuple((w - x, y) for x, y in q[::-1]) for q in Q]


def lettre(c):
    """(quadrilateres, largeur) d'une lettre, coin bas gauche en (0, 0)."""
    w, e, a = W, E, E / 2; ym = 1.72
    if c == "O":
        P = arcs([(w / 2, H - a), (a, H - a), (a, a), (w - a, a), (w - a, H - a), (w / 2, H - a)], .46); return ruban(P), w
    if c == "C": return ruban(arcs([(w - a, H - 1.32), (w - a, H - a), (a, H - a), (a, a), (w - a, a), (w - a, 1.32)], .44)), w
    if c == "U": return ruban(arcs([(a, H), (a, a), (w - a, a), (w - a, H)], .48)), w
    if c == "S": return ruban(arcs([(w - a, H - 1.12), (w - a, H - a), (a, H - a), (a, H / 2), (w - a, H / 2), (w - a, a), (a, a), (a, 1.12)], .42)), w
    if c == "D": return tige(0, e, (0, e, H - e, H)) + ruban(arcs([(e, a), (w - a, a), (w - a, H - a), (e, H - a)], .56)), w
    if c in "PR":
        q = tige(0, e, (0, ym, ym + e, H - e, H)) + ruban(arcs([(e, ym + a), (w - a, ym + a), (w - a, H - a), (e, H - a)], .44)); return (q + [((w - .64, 0), (w, 0), (1.10, ym), (e, ym))] if c == "R" else q), w
    if c == "I": return tige(0, e, (0, H)), e
    if c == "T": w = 1.62; x = (w - e) / 2; return boite(0, x, H - e, H) + boite(x, x + e, H - e, H) + boite(x + e, w, H - e, H) + boite(x, x + e, 0, H - e), w
    if c == "F": return tige(0, e, (0, ym, ym + e, H - e, H)) + boite(e, 1.62, H - e, H) + boite(e, 1.46, ym, ym + e), 1.66
    if c == "N": e = .57; t = 1.95; return tige(0, e, (0, H - t, H)) + tige(w - e, w, (0, t, H)) + [((e, H - t), (w - e, 0), (w - e, t), (e, H))], w
    if c == "M":
        w = 2.28; e = .56; t, b, m = 1.7, .9, w / 2; g = tige(0, e, (0, H - t, H)) + [((e, H - t), (m, b), (m, b + t), (e, H))]; return g + miroir(g, w), w
    if c == "A":
        m, p, s = w / 2, .34, .50; k = (m - p) / H; ya = (m - s) / k; o = lambda y: k * y; i = lambda y: s + k * y; y0, y1 = .92, 1.46
        g = [((0, 0), (s, 0), (i(y0), y0), (o(y0), y0)), ((o(y0), y0), (i(y0), y0), (i(y1), y1), (o(y1), y1)), ((o(y1), y1), (i(y1), y1), (m, ya), (o(ya), ya)), ((o(ya), ya), (m, ya), (m, H), (m - p, H))]
        return g + miroir(g, w) + [((i(y0), y0), (w - i(y0), y0), (w - i(y1), y1), (i(y1), y1))], w
    if c == "K":
        w = 1.95; y = 1.45; s = .64; f = lambda t: (e + t * (w - e), y + t * (H - y)); d = s * (H - y) / (w - e); h = lambda t: (e + t * (w - s - e), y + d + t * (H - y - d)); r = .36
        return tige(0, e, (0, y, y + d, H)) + [(f(0), f(r), h(.12), h(0)), (f(r), f(1), h(1), h(.12)), ((w - .66, 0), (w, 0), f(r), f(0))], w
    raise KeyError(c)


def mot(t, x=0.0, y=0.0, z=0.0):
    """Le mot centre en (x, y), a la hauteur z, tourne vers le pilote. Coordonnees de texture au milieu de la cellule de couleur."""
    p = Piece(); L = [lettre(c) for c in t]; l = sum(w for _, w in L) + G_ * (len(t) - 1); q = -l / 2; V, F = [], []
    for g, w in L:
        for k in g: n = len(V); V += [(x + q + a, y + b - H / 2, z) for a, b in k]; F.append((n, n + 1, n + 2, n + 3))
        q += w + G_
    c = {}; W_, N = [], []                                  # points communs soudes
    for v in V:
        k = (round(v[0], 4), round(v[1], 4))
        if k not in c: c[k] = len(W_); W_.append(v)
        N.append(c[k])
    F = [tuple(N[i] for i in f) for f in F]; return p.ajoute(W_, F, [[(.5 + .1 * (W_[i][0] - x) / l, .5 + .1 * (W_[i][1] - y) / l) for i in f] for f in F], "CKP_VOYANTS")


# couleur (cellule de l'atlas CKP_VOYANTS) de chaque mot
TEINTE = {"OFF": "BLANC", "ON": "VERT", "ON_VERT": "VERT", "ON_BLEU": "BLEU_CLAIR", "AUTO": "BLEU_CLAIR", "MAN": "VERT", "MICRO": "VERT", "MASK": "BLANC", "NORM": "VERT", "DUMP": "AMBRE"}


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    k = 40; S = Image.new("RGB", (1000, 8 * 220), (40, 41, 44)); d = ImageDraw.Draw(S)
    for i, t in enumerate(("OFF", "ON", "AUTO", "MAN", "MICRO", "MASK", "NORM", "DUMP")):
        for j, dx in enumerate((6.2, 18.7)):
            p = mot(t); n = 0
            for f in p.f:
                P = [(k * (p.v[a][0] + dx), 110 + 220 * i - k * p.v[a][1]) for a in f]; n += 2; s = sum(P[a][0] * P[(a + 1) % 4][1] - P[(a + 1) % 4][0] * P[a][1] for a in range(4))
                d.polygon(P, fill=(40, 230, 90) if s < 0 else (255, 0, 255), outline=(0, 60, 0) if j else None)
        v = [q[0] for q in p.v]; print(t, "largeur %.2f mm, %d triangles" % (max(v) - min(v), n))
    S.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/rendus/z_lettres.png")
