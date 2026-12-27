# socle_neuf.py : commandes rondes dans leur repere incline (axe = Z, perpendiculaire a la face du socle) ; essai hors des sources
import sys, math, json
sys.dont_write_bytecode = True
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/"; sys.path[:0] = [Z + "src", Z + "travail"]
import numpy as np
TEXTE = '''def stele(rl, bas, dm, zf, r_trou, tg, haute=False, fin="plastique_noir", e=1.1, tige=0.0):
    """Socle moule des deux commandes rondes (PARK BRAKE, prise statique) [M, photo E, recoupe 03e, 05c et D]. Z : axe du bouton, perpendiculaire a la face avant ; la tole passe en Z = -tg Y.
    rl : demi-largeur du pied, arche en demi-cercle centree sur l'axe ; bas : bord bas du pied, ou la face avant rejoint la tole ; dm : retrait de la paroi, reliee au pied par un conge creux ; zf : face avant ; r_trou : logement du bouton ; tige : rayon laisse ouvert au fond pour la tige d'une tirette."""
    n = 32 if not haute else 128; pied = .2; sol = lambda y: -tg * y; H = lambda y: max(.12, zf - sol(y))
    coins = lambda R, b: (math.atan2(b, -R) % (2 * PI), math.atan2(b, R) % (2 * PI)); A = [2 * PI * i / n for i in range(n)]; g0, d0 = coins(rl, bas)
    j0, j1 = (min(range(n), key=lambda i: abs(A[i] - c)) for c in (g0, d0)); A[j0], A[j1] = g0, d0
    def rayon(a, d):                                     # contour retreci de d, vu de l'axe ; le bord bas ne recule pas
        R = rl - d; cx, sx = math.cos(a), math.sin(a); q = R if sx >= 0 else min(R / max(abs(cx), 1e-9), bas / sx); return q * cx, q * sx
    def rang(d, h):                                      # d(H), h(H) : retrait et hauteur au-dessus de la tole, selon la hauteur H de la face avant a cet endroit
        L = []
        for i, a in enumerate(A):
            x, y = rayon(a, 0)
            for _ in range(4):                           # le retrait depend de la hauteur, donc du point
                D = d(H(y)); R = rl - D; g, dr = coins(R, bas); t = g + (a - g0) * (dr - g) / (d0 - g0) if g0 <= a <= d0 else dr + ((a - d0) % (2 * PI)) * ((g - dr) % (2 * PI)) / ((g0 - d0) % (2 * PI)); x, y = rayon(t, D)
            L.append((x, y, sol(y) + h(H(y))))
        return L
    # section : pied, conge creux de rayon dm (coupe par la face avant quand la paroi manque de hauteur), paroi, arete arrondie e
    ec = lambda h: e * min(1.0, max(0.0, h - .3) / 2.5); hc = lambda h: min(dm, max(.02, h - pied - ec(h))); dc = lambda h: math.sqrt(max(0.0, dm * dm - (dm - hc(h)) ** 2)) if hc(h) < dm else dm
    G = [rang(lambda h: 0, lambda h: -.5)]
    for f in np.linspace(0, 1, 4 if not haute else 11):
        def pt(h, f=f): a = f * math.acos(max(-1.0, min(1.0, 1 - hc(h) / dm))); return dm * math.sin(a), dm * (1 - math.cos(a))
        G.append(rang(lambda h: pt(h)[0], lambda h: pied + pt(h)[1]))
    for a in np.linspace(0, PI / 2, 3 if not haute else 9): G.append(rang(lambda h: dc(h) + ec(h) * (1 - math.cos(a)), lambda h: h - ec(h) * (1 - math.sin(a))))
    b = G[-1]; T = [math.atan2(y, x) for x, y, z in b]; c = lambda r, z: [(r * math.cos(t), r * math.sin(t), z) for t in T]
    if haute: G += [[(x + (r_trou * math.cos(t) - x) * s, y + (r_trou * math.sin(t) - y) * s, zf) for (x, y, z), t in zip(b, T)] for s in (.25, .5, .75, .93)]
    G += [c(r_trou, zf), c(r_trou, zf - 2.4)] if not haute else [c(r_trou + .14, zf), c(r_trou + .04, zf - .05), c(r_trou, zf - .16), c(r_trou, zf - 2.4)]
    return nappe(G, fin, True) + nappe([G[-1], c(tige or r_trou * .5, zf - 2.4)], "fond_joint", True, bouts=(False, not tige))


INCL = math.radians(5.0); TGI = math.tan(math.atan(TG) - INCL)      # axe des commandes rondes : 5 degres au-dessus de l'horizontale, donc 19,4 degres sur la normale de la tole [M, photo E : generatrices, chant et longueur de la lame]


def frein():
    """PARK BRAKE, axe = Z du repere incline. Cylindre fraise en lame symetrique, profil lu sur la photo E (OFF) et recoupe sur la photo 03e (ON) [M]."""
    b = lambda h: stele(14.6, -20.1, 2.5, 7.1, 10.3, TGI, h)
    # demi-lame : distance a l'axe, arriere et avant (Z), epaisseur, rayon des aretes
    D = [(0.0, 17.0, 30.28, 4.9, 1.1), (4.0, 17.0, 30.15, 4.8, 1.1), (9.2, 17.0, 29.5, 4.45, 1.1), (9.9, 17.7, 29.42, 4.4, 1.1), (10.35, 18.6, 29.35, 4.3, 1.1), (11.2, 19.25, 29.2, 4.15, 1.1), (12.6, 19.35, 28.95, 3.85, 1.1), (14.3, 19.3, 28.3, 3.5, 1.1), (15.15, 19.4, 27.4, 3.3, 1.0), (15.55, 19.8, 26.3, 3.1, .9)]
    S = [(-s, *q) for s, *q in D[::-1]] + [(s, *q) for s, *q in D[1:]]; A_ = np.array(S); va = lambda s, i: float(np.interp(s, A_[:, 0], A_[:, i]))
    def bouton(h):
        dq = [(8.6, 5.2), (8.6, 7.9), (9.8, 8.2), (9.8, 17.05), (9.35, 17.5), (4.0, 17.5)] if not h else [(8.6, 5.0), (8.6, 7.85)] + [(9.8 - .35 * (1 - math.sin(a)), 8.25 - .35 * math.cos(a)) for a in np.linspace(0, PI / 2, 5)] + arrondi(9.8, 17.0, 9.3, 17.5, 7) + [(4.0, 17.5)]
        L = S if not h else [(s, *[va(s, i) for i in range(1, 5)]) for s in sorted(set(np.linspace(-15.55, 15.55, 72).round(3)) | {q[0] for q in S})]
        p = tour(dq, 28 if not h else 96, "noir_satin") + le_long([(s, 0, (a + f) / 2, w, f - a, r) for s, a, f, w, r in L], 2 if not h else 8, "noir_satin")
        if h:
            for c in (-1, 1):                            # conge creux entre la face du cylindre et la lame, filet du chant avant
                g = []
                for s in np.linspace(-8.9, 8.9, 41): w = va(s, 3) / 2 - .04; rc = max(.05, min(3.0, math.sqrt(max(0, 9.25 ** 2 - s * s)) - w)); g.append([(c * (w + rc - rc * math.sin(a)), s, 17.47 + rc - rc * math.cos(a)) for a in np.linspace(0, PI / 2, 9)])
                p = p + nappe(g if c < 0 else g[::-1], "noir_satin", False) + ruban([(s, va(s, 2) + .02) for s in np.linspace(-13.6, 13.6, 40)], lambda s: (c * (va(s, 3) / 2 - 1.12), c * (va(s, 3) / 2 - .86)), "fond_joint")
            # marque blanche : du chant avant (11 mm de l'axe) au bout haut de la lame, sur toute la largeur [M, 03e]
            p = p + ruban([(s, va(s, 2) + .035) for s in np.linspace(11.1, 14.9, 12)] + [(15.35, 26.9), (15.59, 26.1), (15.59, 20.3)], lambda s: (.6 - va(s, 3) / 2, va(s, 3) / 2 - .6), "serigraphie")
        return p
    return Famille(("frein",), {"FIXE": b(False), "MOBILE": bouton(False)}, {"FIXE": b(True), "MOBILE": bouton(True)}, None, {"MOBILE": ("rotation", (0, 0, -1), (0, 0, 0), {"OFF": 0, "ON": 90}, False)})
'''
STAT = '''def statique():
    """Tirette de prise statique de secours [M, photos D et 05c] : le socle du frein en plus grand, meme axe incline ; corps cylindrique, bourrelet, dome, noir brillant ; tige cachee au repos [E]."""
    b = lambda h: stele(%(rl)s, %(bas)s, %(dm)s, %(zf)s, %(rt)s, TGI, h, tige=5.6)
    lo = %(lo)s
    hi = %(hi)s
    t = lambda q, n: tour([(5.0, -9.6), (5.0, 5.0)] + q, n, "noir_brillant")
    return Famille(("statique",), {"FIXE": b(False), "MOBILE": t(lo, 24)}, {"FIXE": b(True), "MOBILE": t(hi, 96)}, None, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"POUSSE": 0, "TIRE": 15.0}, False)})
'''
import numpy as _n
def _arc(c, r, a0, a1, n): return [(round(c[0] + r * math.cos(math.radians(a)), 3), round(c[1] + r * math.sin(math.radians(a)), 3)) for a in _n.linspace(a0, a1, n)]
def profil(n1, n2, n3):
    # corps r 11,7 ; bourrelet demi-rond r 12,8 a Z 28,5 ; gorge ; dome de 9,1 mm de rayon, fleche 3,1 mm
    R = (9.1 ** 2 + 3.1 ** 2) / 6.2; return [(11.7, 5.0), (11.7, 25.9), (11.95, 26.2)] + _arc((11.0, 28.3), 1.8, -75, 90, n1) + _arc((9.75, 30.1), .0, 0, 0, 1) + _arc((9.45, 29.95), .3, 270, 180, n2)[:0] + [(9.35, 29.75)] + [(round(R * math.sin(a), 3), round(33.0 - R + R * math.cos(a), 3)) for a in _n.linspace(math.asin(9.1 / R), 0.12 if n3 > 6 else .3, n3)]
S0 = dict(rl=21.2, bas=-20.16, dm=3.0, zf=7.1, rt=13.0, lo=profil(5, 2, 4), hi=profil(17, 5, 14))
def module(stat=None):
    import types; t = open(Z + "src/familles.py", encoding="utf-8").read(); i, j = t.index("def stele("), t.index("def frein():"); u, v, w = t.index("def ruban("), t.index("def statique():"), t.index("# ------------------------------------------------------------------ tirette RAM AIR [M]")
    t = t[:i] + TEXTE + "\n\n" + t[u:v] + STAT % dict(S0, **(stat or {})) + "\n\n" + t[w:]; m = types.ModuleType("familles_essai"); m.__dict__["__file__"] = Z + "src/familles.py"; exec(compile(t, "familles_essai.py", "exec"), m.__dict__); m.TEXTE = t; return m
