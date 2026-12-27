# -*- coding: utf-8 -*-
"""textes.py (Python de l'atelier, sans Blender) : place de chaque texte et pictogramme de la zone, pour les deux cotes, dans H (pouces). Ecrit travail/textes.json, que monte.py donne a gravures.py. Les textes ne sont jamais en miroir : la droite se deduit de la hauteur et de la normale."""
import json, math
from construire import *
from construire import _rigide, rigide_masque as RG


def pose(M, cote):
    """Matrice locale (mm) -> S, puis H ; cote -1 : cote droit de l'avion. u = v x n : le texte se lit toujours a l'endroit."""
    o = vers_H(M[:3, 3], cote); s = np.array([cote, 1, 1.0]); v, n = M[:3, 1] * s, M[:3, 2] * s; v, n = v / np.linalg.norm(v), n / np.linalg.norm(n); v = v - n * (v @ n); v /= np.linalg.norm(v); return R.cadre(o, np.cross(v, n), v, n).tolist()


def liste():
    O = []
    def met(M, genre, noms=None, **k):
        for i, c in enumerate((1, -1)): O.append(dict(M=pose(M, c), genre=genre, noeud=noms[i] if noms else None, **k))
    # chauffage : figure 7.3.18, vue de face ; II a gauche de celui qui regarde, donc a droite de l'occupant
    oi, ni = map(np.array, REP["chauffage"]); Mi = cadre_S(oi, (1, 0, 0), z=ni); B = ("SIE_001_01", "SIE_001_02"); f = lambda x: 4.2 + abs(x) ** 1.4 * .055
    for x, t in ((-7.25, "II"), (0.0, "O"), (7.25, "I")):
        X = np.linspace(-11.3, 11.3, 9); i = int(np.clip(np.searchsorted(X, x) - 1, 0, 7)); a, b = X[i], X[i + 1]
        if t == "O": M = tra(0, 0, 4.2)
        else: M = tra(x, 0, f(a) + (f(b) - f(a)) * (x - a) / (b - a)) @ rot("Y", -math.degrees(math.atan2(f(b) - f(a), b - a)))
        met(Mi @ M, "texte", B, t=t, h=4.6 if t != "O" else 4.3, style="gras", nuit=True, n=.08 if t != "O" else .16)
    pic = [dict(ligne=[(-4.4, -4.2), (4.4, -4.2), (4.4, 4.2), (-4.4, 4.2)], ep=.45, boucle=True, couleur="blanc"), dict(ligne=[(-2.9, 2.9), (-2.1, -1.6), (-1.5, -2.6), (2.9, -2.6), (2.9, -1.6), (-.9, -1.4), (-1.7, 2.9)], ep=.42, boucle=True, couleur="blanc")] + [dict(ligne=[(x + .32 * math.sin(t), -.7 + t / 6.28 * 2.6) for t in np.linspace(0, 6.28, 7)] , ep=.4, couleur="blanc") for x in (0.1, 1.3, 2.5)]
    A_ = ("SIE_005_01_ASSISE", "SIE_005_02_ASSISE"); met(Mi @ tra(0, 15.4, 1.6), "dessin", A_, t=pic, nuit=True); met(Mi @ tra(0, -13.4, 1.6), "dessin", A_, t=[dict(cercle=(x, 0, 1.05), couleur="blanc") for x in (-8.4, -5.9, 7.2)], nuit=True)
    # plaquette SIE_014 de la sangle qui tient la boucle : lue par quelqu'un debout devant le siege [E pour le sens]
    import sangles as SA
    sp = SA.positionneur(); pt, _, n_, _ = sp.repere(np.array(sp.c.abscisse(2, 33.0))); n_ = n_ * np.sign(n_[1]); M = np.eye(4); M[:3, 0] = (1, 0, 0); M[:3, 2] = n_; M[:3, 1] = np.cross(n_, (1, 0, 0)); M[:3, 3] = pt + n_ * (SA.EP / 2); met(M, "texte", ("SIE_013_01", "SIE_013_02"), t="SEAT BUCKLE\nPOSITIONER\nONLY", h=2.1, style="gras", couleur="noir", nuit=False, n=.12)
    # masque : figures 7.11.2 et 7.11.3. Haut du texte : cote du tuyau
    Q = np.array([[0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]]); H = lambda s, e, w, a=0.0: RG(MQ._M(s, e, w, a)) @ Q      # X local vers la droite (-e), Y vers le tuyau (+s)
    k = -math.degrees(math.atan(1 / 36)); z = lambda s: 36 + (s - 120) / 36; F = ("SIE_023_02_MASQUE", "SIE_023_01_MASQUE"); C = ("SIE_017_02", "SIE_017_01"); G = ("SIE_020_02", "SIE_020_01")
    for s, e, t, h in ((136.4, -8, "EMERGENCY", 1.9), (121.6, 10.6, "PRESS\nTO\nTEST", 1.6)): met(H(s, e, z(s), k), "texte", F, t=t, h=h, style="gras", nuit=False)
    met(H(122, -8, z(122), k), "dessin", F, t=[dict(ligne=[(12.6 * math.sin(a), 12.6 * math.cos(a)) for a in np.linspace(.95, 1.95, 8)], ep=.4, couleur="blanc"), dict(poly=[(12.6 * math.sin(1.95) + dx, 12.6 * math.cos(1.95) + dy) for dx, dy in ((-.9, .5), (.9, .2), (-.3, -1.2))], couleur="blanc")], nuit=False)
    bande = lambda s: H(s, 16.5, z(s) + .12 + 1.6, k)
    met(bande(151.6), "texte", C, t="N", h=2.4, style="gras", nuit=False); met(bande(142.6), "texte", C, t="100%", h=1.9, style="gras", nuit=False); met(bande(139.2), "texte", C, t="PUSH", h=1.9, style="gras", nuit=False); met(bande(134.6), "dessin", C, t=[dict(ligne=[(-2.6, 1.2), (2.6, 1.2), (0, -1.3)], ep=.34, boucle=True, couleur="blanc")], nuit=False)
    vq = np.linspace(-1, 1, 7); g = RG(MQ._M(76, 0, 31))
    for i, t in ((4, "KEEP\nCLOSED"), (1, "WITHOUT\nGOGGLES")):
        q0, q1 = vq[i], vq[i + 1]; p = lambda q, x: np.array([x + 3.5 * q * q, 27 * q, -9.5 * q * q - 1.2 + 3.4 + 3.2]); a, b, c = p(q0, 0), p(q1, 0), p(q0, 1); ex, ey = c - a, b - a; nn = np.cross(ex, ey); nn /= np.linalg.norm(nn); up = ex - nn * (ex @ nn); up /= np.linalg.norm(up); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(up, nn), up, nn, (a + b) / 2; met(g @ M, "texte", G, t=t, h=1.55, style="gras", nuit=False, etroit=.92)
    met(g @ tra(0, 0, 5.4) @ Q, "dessin", G, t=[dict(ligne=[(-.75, -3.4), (.75, -3.4), (.75, .8), (1.9, .8), (0, 3.4), (-1.9, .8), (-.75, .8)], ep=.32, boucle=True, couleur="blanc")], nuit=False, n=.14)
    b = MQ.pose_boite_bruit(); L = lambda x, y, w=13.0: _rigide(b @ tra(x, y, w)) @ np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])
    met(L(7.2, -2), "texte", F, t="NOISE REDUCTION", h=1.45, nuit=False, etroit=.95); met(L(4.9, -8.8), "texte", F, t="OFF WHEN STOWED", h=1.0, nuit=False); met(L(0, -2.4), "texte", F, t="OFF", h=1.8, nuit=False, style="gras"); met(L(0, 18.0), "texte", F, t="ON", h=1.8, nuit=False, style="gras")
    return O


def touche(P, D, S):
    """Distance (mm) du premier triangle de S le long de chaque rayon, et cosinus de sa normale."""
    a, u, v = S[:, 0], S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]; Rr = np.full(len(P), np.inf); F = np.zeros(len(P))
    for i, (o, d) in enumerate(zip(P, D)):
        h = np.cross(d, v); den = (u * h).sum(1); k = np.abs(den) > 1e-9; dn = np.where(k, den, 1); q = o - a; s = np.where(k, (q * h).sum(1) / dn, -1); w = np.cross(q, u); t = np.where(k, (d * w).sum(1) / dn, -1); z = np.where(k, (v * w).sum(1) / dn, -1); g = (s >= 0) & (t >= 0) & (s + t <= 1) & (z > 0)
        if g.any(): j = np.nonzero(g)[0][np.argmin(z[g])]; Rr[i] = z[j]; n = np.cross(u[j], v[j]); F[i] = -(n @ d) / np.linalg.norm(n)
    return Rr, F


def points(e):
    """Points d'essai d'un texte (centre et coins) ou d'un dessin (ses traces), en mm dans son plan."""
    if e["genre"] == "texte": L = e["t"].split("\n"); w = max(map(len, L)) * e["h"] * .6 * e.get("etroit", 1.0) / 2; h = (e["h"] * (1 + 1.42 * (len(L) - 1))) / 2; return np.array([(0, 0), (-w, -h), (w, -h), (w, h), (-w, h), (0, h), (0, -h), (w, 0), (-w, 0)])
    Q = []
    for t in e["t"]: Q += [tuple(p) for p in t.get("poly", t.get("ligne", []))]; c = t.get("cercle"); Q += [(c[0] + c[2] * math.cos(a), c[1] + c[2] * math.sin(a)) for a in np.linspace(0, 6.28, 7)] if c else []
    return np.array(Q)


def ecarts(e, S, av=5.0):
    """Ecart (mm) entre le texte pose et la surface sous chacun de ses points ; negatif : il est enfonce."""
    M = np.array(e["M"]); c = 1 if M[0, 3] > 0 else -1; m = np.array([c, 1, 1.0]); s = lambda p: (np.asarray(p) * m - np.array([AXE_X, 0, -140.0])) * 25.4; d = M[:3, 2] / np.linalg.norm(M[:3, 2]) * m
    P = np.array([s(M[:3, 3] + M[:3, 0] * x + M[:3, 1] * y + M[:3, 2] * (e.get("n", .06) + av)) for x, y in points(e)]); r, F = touche(P, np.repeat(-d[None], len(P), 0), S[c]); return r - av, F


def surfaces():
    import croise as X
    N = tous(); return {c: np.concatenate([X.triangles(n.lots) for n in N if c in getattr(n, "cotes", (1, -1))]) for c in (1, -1)}


def assied(O, S):
    """Remonte le long de sa normale tout texte qu'une facette de la forme basse recouvrirait (moins de 0,9 mm : au-dela, c'est une autre piece posee devant)."""
    nb = 0
    for e in O:
        g, _ = ecarts(e, S); g = g[np.isfinite(g) & (g > -.9)]
        if len(g) and g.min() < .035: M = np.array(e["M"]); M[:3, 3] += M[:3, 2] / np.linalg.norm(M[:3, 2]) * (.06 - g.min()) / 25.4; e["M"] = M.tolist(); nb += 1
    return nb


if __name__ == "__main__":
    finitions(); O = liste(); S = surfaces(); n = assied(O, S); json.dump(O, open(T + "textes.json", "w", encoding="utf8"), indent=0); G = [ecarts(e, S)[0] for e in O]; print(len(O), "textes et dessins,", n, "remontes ; enfonces :", sum((g < .02).any() for g in G), "; plus grand jour %.2f mm" % max(g[np.isfinite(g)].max() for g in G))
