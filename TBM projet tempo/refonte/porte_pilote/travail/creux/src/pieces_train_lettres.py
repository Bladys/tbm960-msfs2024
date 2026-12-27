# -*- coding: utf-8 -*-
"""Inscriptions de la roue avant : formes, places, et leur relief dans la planche de la roue. Sans Blender (numpy) : lu par pieces_train_roue.py et par peindre_train.py.

Constat 25 du cahier des trains : les lettres de la jante et les petits textes du pneu etaient des volumes (8 000 triangles, 343 morceaux de moins de 6 mm) ; au premier niveau allege ils
disparaissaient et laissaient leur ombre, des lettres noires. Ils sont maintenant dans la carte de relief, vus a tous les niveaux. Les grandes lettres du flanc (GOODYEAR, FLIGHT EAGLE) restent
en volume de pres, parce que leur bord se voit de profil ; la meme lettre est aussi dans le relief, juste dessous : quand le volume s'efface au niveau 1, rien ne bouge.

Repere d'une face de la roue : (p, q, s), s vers l'exterieur ; r = distance a l'axe ; phi = angle horaire en degres (0 en haut). Une lettre se dessine en (u, v) : u dans le sens de lecture, v vers le bord."""
import math
import numpy as np

RAD = math.pi / 180


def ligne(chaine, larg, H, r, phi0, phi1):
    """Repartit une ligne de lettres de hauteur H entre deux angles horaires, au rayon r : [(caractere, angle)]. larg : largeur de chaque caractere, en hauteurs."""
    w = [larg(c) * H for c in chaine]; L = (phi1 - phi0) * RAD * r; e = (L - sum(w)) / max(len(chaine) - 1, 1); u, out = 0.0, []
    for c, x in zip(chaine, w):
        if c != " ": out.append((c, phi0 + (u + x / 2) / r / RAD))
        u += x + e
    return out


# lettres au trait (caracteres coules ou moules de petite taille) : largeur, puis polylignes dans une boite de hauteur 1
TRAITS = {
    "A": (.62, [[(0, 0), (.31, 1), (.62, 0)], [(.11, .34), (.51, .34)]]), "B": (.55, [[(0, .53), (0, 1), (.40, 1), (.52, .77), (.40, .53), (0, .53), (0, 0), (.42, 0), (.55, .27), (.40, .53)]]),
    "C": (.56, [[(.55, .82), (.40, 1), (.17, 1), (0, .75), (0, .25), (.17, 0), (.40, 0), (.55, .18)]]), "D": (.56, [[(0, 0), (0, 1), (.32, 1), (.56, .72), (.56, .28), (.32, 0), (0, 0)]]),
    "E": (.50, [[(.50, 1), (0, 1), (0, 0), (.50, 0)], [(0, .52), (.40, .52)]]), "F": (.50, [[(.50, 1), (0, 1), (0, 0)], [(0, .52), (.40, .52)]]),
    "G": (.58, [[(.55, .84), (.41, 1), (.17, 1), (0, .75), (0, .25), (.17, 0), (.42, 0), (.58, .16), (.58, .46), (.34, .46)]]), "H": (.56, [[(0, 0), (0, 1)], [(.56, 0), (.56, 1)], [(0, .52), (.56, .52)]]),
    "I": (.0, [[(0, 0), (0, 1)]]), "K": (.56, [[(0, 0), (0, 1)], [(.54, 1), (.06, .46), (.56, 0)]]), "L": (.48, [[(0, 1), (0, 0), (.48, 0)]]), "N": (.56, [[(0, 0), (0, 1), (.56, 0), (.56, 1)]]),
    "O": (.58, [[(.17, 0), (0, .25), (0, .75), (.17, 1), (.41, 1), (.58, .75), (.58, .25), (.41, 0), (.17, 0)]]), "P": (.54, [[(0, 0), (0, 1), (.38, 1), (.54, .76), (.38, .50), (0, .50)]]),
    "Q": (.58, [[(.17, 0), (0, .25), (0, .75), (.17, 1), (.41, 1), (.58, .75), (.58, .25), (.41, 0), (.17, 0)], [(.34, .26), (.60, -.04)]]), "R": (.55, [[(0, 0), (0, 1), (.38, 1), (.54, .77), (.38, .53), (0, .53)], [(.30, .53), (.55, 0)]]),
    "S": (.54, [[(.52, .86), (.26, 1), (.02, .78), (.10, .56), (.44, .44), (.52, .22), (.28, 0), (.02, .14)]]), "T": (.56, [[(0, 1), (.56, 1)], [(.28, 1), (.28, 0)]]), "U": (.56, [[(0, 1), (0, .22), (.16, 0), (.40, 0), (.56, .22), (.56, 1)]]),
    "W": (.86, [[(0, 1), (.22, 0), (.43, .80), (.64, 0), (.86, 1)]]), "Y": (.58, [[(0, 1), (.29, .46), (.58, 1)], [(.29, .46), (.29, 0)]]), "0": (.52, [[(.15, 0), (0, .24), (0, .76), (.15, 1), (.37, 1), (.52, .76), (.52, .24), (.37, 0), (.15, 0)]]),
    "1": (.22, [[(0, .78), (.20, 1), (.20, 0)]]), "2": (.52, [[(0, .78), (.26, 1), (.52, .74), (0, 0), (.52, 0)]]), "5": (.52, [[(.50, 1), (.06, 1), (.02, .55), (.32, .62), (.52, .32), (.30, 0), (0, .10)]]),
    "6": (.52, [[(.46, .94), (.14, .86), (0, .34), (.24, 0), (.52, .28), (.26, .54), (.02, .42)]]), "9": (.52, [[(.06, .06), (.38, .14), (.52, .66), (.28, 1), (0, .72), (.26, .46), (.50, .58)]]),
    "-": (.26, [[(0, .48), (.26, .48)]]), ".": (.16, [[(0, .07), (.16, .07)]]), " ": (.42, [])}


def _libres(L):
    """Pour chaque polyligne d'une lettre : son debut et sa fin sont-ils a l'air libre (et donc a fermer), ou poses sur un autre trait ?"""
    def loin(q, a, b): q, a, b = (np.array(x, float) for x in (q, a, b)); u = b - a; return math.dist(q, a + float(np.clip((q - a) @ u / max(u @ u, 1e-12), 0, 1)) * u) > .035
    return [tuple(all(loin(P[e], a, b) for m, R in enumerate(L) for i, (a, b) in enumerate(zip(R, R[1:])) if (m, i) != (k, 0 if e == 0 else len(P) - 2)) for e in (0, -1)) for k, P in enumerate(L)]


LIBRES = {c: _libres(L) for c, (_, L) in TRAITS.items()}


# lettres pleines du flanc : (contour, trous) dressees, hauteur 1 ; elles sont ensuite penchees. Formes relevees sur le flanc du N842MA deroule en polaire [P]
def _ovale(cx, cy, a, b, n, d0=-180.0, d1=180.0, p=2.35):
    """Ovale un peu carre, comme les O moules du flanc."""
    plein = abs(d1 - d0) >= 360; T = [math.radians(d0 + (d1 - d0) * i / (n if plein else n - 1)) for i in range(n)]; s = lambda v: math.copysign(abs(v) ** (2 / p), v)
    return [(cx + a * s(math.cos(t)), cy + b * s(math.sin(t))) for t in T]


_O = (_ovale(.625, .5, .625, .5, 22), [_ovale(.625, .5, .215, .26, 12)])
GRASSES = {
    "G": ([(1.25, .28), (1.25, .55), (.66, .55), (.66, .38), (.84, .38)] + _ovale(.625, .5, .205, .26, 9, 300, 60) + [(.86, .64), (1.24, .64)] + _ovale(.625, .5, .625, .5, 22, 42, 310), []), "O": _O,
    "D": ([(0, 0)] + _ovale(.74, .5, .49, .5, 13, -90, 90) + [(0, 1)], [[(.42, .25)] + _ovale(.60, .5, .20, .25, 9, -90, 90) + [(.42, .75)]]),
    "Y": ([(.31, 0), (.92, 0), (.92, .40), (1.23, .84), (1.23, 1), (.78, 1), (.78, .86), (.69, .68), (.60, .86), (.60, 1), (0, 1), (0, .84), (.31, .40)], []),
    "E": ([(0, 0), (1.2, 0), (1.2, .23), (.50, .23), (.50, .40), (1.0, .40), (1.0, .60), (.50, .60), (.50, .77), (1.2, .77), (1.2, 1), (0, 1)], []),
    "A": ([(0, 0), (.60, 0), (.60, .15), (.49, .15), (.54, .25), (1.01, .25), (1.06, .15), (.95, .15), (.95, 0), (1.55, 0), (1.55, .15), (1.43, .15), (1.06, 1), (.48, 1), (.12, .15), (0, .15)], [[(.63, .44), (.91, .44), (.79, .74), (.75, .74)]]),
    "R": ([(0, 0), (.62, 0), (.62, .15), (.53, .15), (.53, .35), (.70, .35), (.90, 0), (1.5, 0), (1.5, .15), (1.37, .15), (1.23, .41), (1.40, .57), (1.40, .83), (1.16, 1), (0, 1), (0, .85), (.10, .85), (.10, .15), (0, .15)], [[(.53, .56), (.84, .56), (.92, .67), (.84, .78), (.53, .78)]]),
    "*": ([(-.71, .14), (-.58, -.04), (-.30, .10), (.09, .43), (.25, .58), (.24, .72), (.48, .78), (.42, .88), (.68, .93), (.62, 1.01), (.88, 1.08), (.76, 1.13), (-.10, 1.12), (-.38, .82), (-.60, .47)], [])}      # pied aile, deja penche, centre en u = 0
MOYENNES = {                                                # FLIGHT EAGLE : memes lettres larges, moins grasses [P] ; F L I G H caches par la fourche sur la photo : dessines dans le meme style [E]
    "F": ([(0, 0), (.36, 0), (.36, .37), (.98, .37), (.98, .59), (.36, .59), (.36, .78), (1.15, .78), (1.15, 1), (0, 1)], []), "L": ([(0, 0), (1.10, 0), (1.10, .22), (.36, .22), (.36, 1), (0, 1)], []), "I": ([(0, 0), (.36, 0), (.36, 1), (0, 1)], []),
    "G": ([(.36, 0), (.82, 0), (1.15, .22), (1.15, .54), (.62, .54), (.62, .36), (.80, .36), (.70, .21), (.47, .21), (.35, .36), (.35, .64), (.47, .79), (.71, .79), (.81, .68), (1.15, .68), (.84, 1), (.36, 1), (0, .74), (0, .26)], []),
    "H": ([(0, 0), (.36, 0), (.36, .40), (.88, .40), (.88, 0), (1.24, 0), (1.24, 1), (.88, 1), (.88, .61), (.36, .61), (.36, 1), (0, 1)], []), "T": ([(.54, 0), (.90, 0), (.90, .78), (1.44, .78), (1.44, 1), (0, 1), (0, .78), (.54, .78)], []),
    "E": ([(0, 0), (1.15, 0), (1.15, .21), (.36, .21), (.36, .40), (1.02, .40), (1.02, .60), (.36, .60), (.36, .79), (1.15, .79), (1.15, 1), (0, 1)], []), "A": ([(0, 0), (.38, 0), (.50, .20), (1.10, .20), (1.22, 0), (1.60, 0), (1.05, 1), (.55, 1)], [[(.62, .39), (.98, .39), (.80, .72)]])}

# ================================================================== places
TRAIT, PLEIN, CASE = "trait", "plein", "case"


def rangs_jante(c):
    """Inscriptions coulees d'une demi-jante : (sur la couronne, sur le voile, cases de numero). Places, hauteurs et rayons releves sur les deux demi-jantes photographiees, deroulees en polaire
    (moyenne des deux) ; angles comptes depuis un boulon [C], phase sur l'avion [V], hauteurs ramenees a celles du film [V]. Un rang : chaine, hauteur, rayon, angles, demi-largeur du trait, relief, chasse."""
    a = {1: -28.0, -1: 148.0}[c]; cour = [("WARNING", .135, 2.660, a - 39.0, a - 12.0, .021, .018, 1.35)]
    for x, r, p0, p1 in (("DEFLATE", 2.615, -8.0, 15.4), ("TIRE", 2.615, 20.1, 32.8), ("BEFORE", 2.412, -41.7, -20.6), ("LOOSENING", 2.412, -15.4, 14.6), ("NUTS", 2.412, 20.0, 34.2), ("ASSY.", 2.775, 66.0, 81.0), ("TSO-C26C", 2.418, 74.5, 103.0),
                         ("TORQUE", 2.665, 135.2, 153.7), ("NUTS", 2.665, 157.0, 170.7), ("TO", 2.665, 174.4, 180.4), ("90", 2.665, 184.1, 189.3), ("IN-LBS", 2.665, 193.2, 212.9),
                         ("PARKER", 2.655, 229.6, 248.4), ("HANNIFIN", 2.655, 252.3, 275.8), ("USA", 2.655, 279.2, 291.2), ("5.00-5", 2.428, 238.5, 257.0), ("TYPE", 2.428, 260.4, 273.8), ("III", 2.428, 278.2, 283.4)):
        cour.append((x, .108, r + .012, a + p0, a + p1, .0155, .017, 1.35))
    voile = [(x, .115, r, a + p0, a + p1, .016, .017, 1.3) for x, r, p0, p1 in (("SERIAL", 1.735, 19.7, 46.5), ("NO.", 1.735, 50.4, 61.0), ("LOT", 1.755, 271.5, 283.9), ("NO.", 1.755, 288.0, 298.5))]
    return cour, voile, [(a + 64.3, a + 91.5, 1.735, .100), (a + 301.7, a + 327.5, 1.755, .096)]


def origine_pneu(c): return {1: 237.5, -1: 270.5}[c]      # angle du milieu de GOODYEAR ; a droite [E] : le repere rouge (148 deg) tombe entre EAGLE et le petit texte


def rangs_pneu(c):
    """Petit texte du flanc, entre EAGLE et GOODYEAR : trois lignes visibles mais illisibles sur les photos ; teneur [O], repartition [E]."""
    a = origine_pneu(c) - 89.0; return [("5.00-5", .24, 5.24, a - 10.5, a + 10.5, .025, .021, 1.0), ("10 PLY RATING", .17, 4.22, a - 18.0, a + 18.0, .020, .019, 1.0), ("TUBELESS", .15, 3.97, a - 11.0, a + 11.0, .019, .018, 1.0)]


def grandes_pneu(c):
    """Grandes lettres du flanc : (contour, trous, angle, rayon, relief). GOODYEAR : place sur le TBM 960 [V], angles entre lettres, hauteur et pente [P] N842MA."""
    out = []
    for jeu, L, H, rc, pente, haut in ((GRASSES, zip("GOOD*YEAR", (-51.0, -38.6, -25.6, -12.6, 0.0, 12.8, 24.3, 37.3, 51.8)), .69, 4.92, .27, .028), (MOYENNES, zip("FLIGHTEAGLE", (-241.4, -231.8, -224.6, -217.4, -207.0, -196.5, -181.9, -171.5, -161.6, -152.2, -141.9)), .48, 4.85, .22, .024)):
        for ch, d in L:
            ext, trous = jeu[ch]; w = 0 if ch == "*" else max(x for x, _ in ext); m = lambda P: [((x - w / 2 + (0 if ch == "*" else pente * (y - .5))) * H, (y - .5) * H) for x, y in P]; out.append((m(ext), [m(t) for t in trous], origine_pneu(c) + d, rc, haut))
    return out


REPERE_ROUGE = (148.0, .55, 3.02, 3.80)      # repere de glissement peint a cheval sur la jante et le pneu, face droite : angle, largeur, rayons [P] TBM 960 n. 1469, place par rapport a la valve ; largeur [E]


# ================================================================== relief
def _decoupe(rangs, grandes=(), cases=()):
    """Liste de formes elementaires : (sorte, angle, rayon du centre, donnees, hauteur, demi-boite en u, demi-boite en v)."""
    out = []
    for ch, H, r, p0, p1, demi, haut, chasse in rangs:
        for c, phi in ligne(ch, lambda c: TRAITS[c][0] * chasse, H, r, p0, p1):
            w, L = TRAITS[c]; G = [((x0 - w / 2) * H * chasse, (y0 - .5) * H, (x1 - w / 2) * H * chasse, (y1 - .5) * H) for q in L for (x0, y0), (x1, y1) in zip(q, q[1:])]; out.append((TRAIT, phi, r, (G, demi), haut, w / 2 * H * chasse + demi + .02, H / 2 + demi + .02))
    for ext, trous, phi, r, haut in grandes:
        A = np.array(ext); out.append((PLEIN, phi, r, [ext] + list(trous), haut, float(np.abs(A[:, 0]).max()) + .02, float(np.abs(A[:, 1]).max()) + .02))
    for p0, p1, r, demi in cases:
        w = (p1 - p0) / 2 * RAD * r; out.append((CASE, (p0 + p1) / 2, r, (w, demi), .020, w + .05, demi + .05))
    return out


def _au_segment(u, v, a, b, c, d):
    """Distance des points (u, v) au segment (a, b)-(c, d)."""
    x, y = c - a, d - b; t = np.clip(((u - a) * x + (v - b) * y) / max(x * x + y * y, 1e-12), 0, 1); return np.hypot(u - a - t * x, v - b - t * y)


def _dedans(P, u, v):
    """Points dans le polygone P (regle du pair et de l'impair)."""
    q = np.zeros(u.shape, bool)
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if b != d: q ^= ((b > v) != (d > v)) & (u < (c - a) * (v - b) / (d - b) + a)
    return q


BISEAU = .030      # largeur du bord arrondi des grandes lettres et des cases


def hauteur(formes, phi, r):
    """Relief (pouces) et part de crete (0 a 1) aux points (phi en degres, r en pouces)."""
    n = len(phi); h, t = np.zeros(n, np.float32), np.zeros(n, np.float32); o = np.argsort(phi); ps = phi[o]
    for sorte, p0, rc, G, haut, du, dv in formes:
        e = du / max(rc - dv, .3) / RAD + .2
        for k in (-360.0, 0.0, 360.0):
            i, j = np.searchsorted(ps, (p0 + k - e, p0 + k + e))
            if j <= i: continue
            I = o[i:j]; v = r[I] - rc; g = np.abs(v) < dv; I = I[g]; v = v[g]
            if not len(I): continue
            u = (phi[I] - p0 - k) * RAD * r[I]
            if sorte == TRAIT:                                      # cordon rond : la lettre au trait est un boudin de la largeur du trait
                S, demi = G; d = np.min([_au_segment(u, v, *s) for s in S], axis=0) / demi; x = np.clip(1 - d * d, 0, 1); f = x * np.sqrt(x)
            else:
                if sorte == PLEIN:
                    q = _dedans(G[0], u, v)
                    for b in G[1:]: q &= ~_dedans(b, u, v)
                    d = np.min([_au_segment(u, v, *a, *b) for P in G for a, b in zip(P, P[1:] + P[:1])], axis=0); d = np.where(q, d, 0)
                else: d = np.maximum(0, np.minimum(G[0] - np.abs(u), G[1] - np.abs(v)))
                x = np.clip(d / BISEAU, 0, 1); f = x * (2 - x)
            h[I] = np.maximum(h[I], haut * f); t[I] = np.maximum(t[I], f)
    return h, t


def grave(P, num, ORDRE, nor, c, orm, K, vide, teinte=((.480, .473, .450), .40), rouge=((.200, .024, .018), .55)):
    """Ecrit dans les cartes de la roue (relief DirectX, couleur, rugosite) toutes les inscriptions, et le repere rouge de glissement. P : position H de chaque pixel, lignes de l'image du haut vers le bas.
    La pente se calcule d'un demi-pixel a l'autre dans l'espace, donc juste aussi quand un ilot est tourne ou reduit. Rend le nombre de pixels changes."""
    n = num.shape[0]; T2 = np.linalg.inv(np.asarray(K.T2H, float)); axe = np.asarray(K.AXE, float); est = lambda f: (num == ORDRE.index(f)) & ~vide if f in ORDRE else np.zeros(num.shape, bool); total = 0; plat = P.reshape(-1, 3); nl, cl, ol = nor.reshape(-1, 3), c.reshape(-1, 3), orm.reshape(-1, 3)

    def face(Q, s):
        """Points H -> (cote |X|, angle horaire, rayon) vus de la face s (1 : gauche)."""
        T = Q @ T2[:3, :3].T + T2[:3, 3] - axe; p, q = T[:, 1], s * T[:, 2]; return s * T[:, 0], -np.degrees(np.arctan2(q, p)), np.hypot(p, q)
    zones = (("jante_argent", lambda z, r: (z > 1.88) & (r > 2.30) & (r < 2.95), lambda s: _decoupe(rangs_jante(s)[0]), True), ("jante_creux", lambda z, r: (np.abs(z - 1.02) < .03) & (r > 1.45) & (r < 2.03), lambda s: _decoupe(rangs_jante(s)[1], (), rangs_jante(s)[2]), True),
             ("pneu", lambda z, r: (z > 1.6) & (r > 3.70) & (r < 5.90), lambda s: _decoupe(rangs_pneu(s), grandes_pneu(s)), False))
    for fin, ou, formes, peint in zones:
        I = np.flatnonzero(est(fin)); X = plat[I]
        for s in (1, -1):
            z, phi, r = face(X, s); g = ou(z, r); J, Y = I[g], X[g].astype(np.float64)
            if not len(J): continue
            # voisins de chaque pixel dans le meme ilot : ecart de position par pixel, en x puis en y
            D = []
            for pas in (1, n):
                a, b = np.clip(J + pas, 0, n * n - 1), np.clip(J - pas, 0, n * n - 1); da, db = plat[a] - Y, Y - plat[b]; la, lb = np.linalg.norm(da, axis=1), np.linalg.norm(db, axis=1); m = np.minimum(la, lb); lim = 1.7 * np.maximum(m, 1e-5); oa, ob = la <= lim, lb <= lim
                D.append((da * oa[:, None] + db * ob[:, None]) / np.maximum(oa.astype(int) + ob, 1)[:, None])
            F = formes(s); H = lambda Q: hauteur(F, *face(Q, s)[1:]); h, t = H(Y); pente = []
            for d in D: l = np.maximum(np.linalg.norm(d, axis=1), 1e-5); pente.append((H(Y + d / 2)[0] - H(Y - d / 2)[0]) / l)
            k = np.flatnonzero((t > 0) | (np.abs(pente[0]) > 1e-4) | (np.abs(pente[1]) > 1e-4)); q = J[k]; v = nl[q] * 2 - 1; v[:, 0] -= np.clip(pente[0][k], -1.6, 1.6); v[:, 1] -= np.clip(pente[1][k], -1.6, 1.6); nl[q] = v / np.linalg.norm(v, axis=1, keepdims=True) * .5 + .5; total += len(k)
            if peint:
                cases = hauteur(_decoupe((), (), rangs_jante(s)[2]), *face(Y[k], s)[1:])[1] > 0 if fin == "jante_creux" else np.zeros(len(k), bool); w = np.where(cases, 0, np.clip((t[k] - .30) / .45, 0, 1)).astype(np.float32); w = w * w * (3 - 2 * w); cl[q] = cl[q] * (1 - w[:, None]) + np.array(teinte[0], np.float32) * w[:, None]; ol[q, 1] = ol[q, 1] * (1 - w) + teinte[1] * w
    a0, larg, r0, r1 = REPERE_ROUGE; rouges = 0
    for fin in ("jante_argent", "jante_levre", "pneu"):                # trait de peinture passe au pinceau : bords a peine ondules
        I = np.flatnonzero(est(fin)); z, phi, r = face(plat[I], -1); u = ((phi - a0 + 180) % 360 - 180) * RAD * r; b = larg / 2 + .012 * np.sin(9.0 * r + 1.0) + .007 * np.sin(23.0 * r); e = .006 * np.sin(11.0 * u) + .005 * np.sin(31.0 * u + 2.0)
        w = (np.clip((b - np.abs(u)) / .012 + .5, 0, 1) * np.clip((r - r0 - e) / .012 + .5, 0, 1) * np.clip((r1 + e - r) / .012 + .5, 0, 1) * (z > 1.9)).astype(np.float32); k = w > .003; q = I[k]; w = w[k]; cl[q] = cl[q] * (1 - w[:, None]) + np.array(rouge[0], np.float32) * w[:, None]; ol[q, 1] = ol[q, 1] * (1 - w) + rouge[1] * w; rouges += int(k.sum())
    return total, rouges
