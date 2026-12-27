# -*- coding: utf-8 -*-
"""Troisieme serie : corrections directes du module (suite.txt n'est plus utilise)."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)


# la boite de la grille coupait le nez de la grande oreille (Z 3,80)
r('(-6.05, 14.1, -3.0), (6.05, 29.25, 3.7), "CORPS_FUT", 11000,', '(-6.05, 14.1, -3.0), (6.05, 29.25, 3.95), "CORPS_FUT", 11000,')
r('''def reunit(nom, *L):
    """Un seul objet a partir de fonderies et de pieces ; chaque coque garde ses normales."""
    R = []
    for i, p in enumerate(L):
        o = p if hasattr(p, "data") else objet(p.T(K.T2H), "%s_%02d" % (nom, i))
''', '''def rond(z0, z1, r, n, fin, ch=0.0):
    """Rondelle ou entretoise pleine : le trou est cache par la piece qui la traverse."""
    return revolution([(z0, 0), (z0, r - ch), (z0 + ch, r), (z1 - ch, r), (z1, r - ch), (z1, 0)] if ch else [(z0, 0), (z0, r), (z1, r), (z1, 0)], n, fin)


def net(p):
    """Retire les sommets dont aucune face ne se sert (il en reste sous les six pans)."""
    u = np.unique([i for f in p.f for i in f]); k = np.zeros(len(p.v), int); k[u] = np.arange(len(u)); q = Piece(); q.v = p.v[u]; q.f = [tuple(int(k[i]) for i in f) for f in p.f]; q.uv, q.m = p.uv, p.m; return q


def reunit(nom, *L, lisse=35.0):
    """Un seul objet a partir de fonderies et de pieces ; chaque coque garde ses normales."""
    R = []
    for i, p in enumerate(L):
        o = p if hasattr(p, "data") else objet(net(p).T(K.T2H), "%s_%02d" % (nom, i), angle=lisse)
''')
r('fin); p.angle = 75.0; return p.T(M)', 'fin); return p.T(M)')
r('"mastic_creme"); p.angle = 80.0; return p', '"mastic_creme"); return p')
r('N = [(y0 + .03, -.06), (y0, .006), (y0 + .055, .032), (y1 - .055, .032), (y1, .006)]', 'N = [(y0, -.03), (y0 + .05, .032), (y1 - .05, .032), (y1, -.03)]')
r('H = (0, .07, .13, h, h + .06, 2 * h + .13); nk = len(N)', 'H = (0, .08, h, h + .08, 2 * h + .08); nk = len(N)')
r('return reunit("CORPS_MASTIC", o, p)', 'return reunit("CORPS_MASTIC", o, p, lisse=75.0)')
r('"mastic_axe", 380, "mastic_noir", .04)', '"mastic_axe", 560, "mastic_noir", .04, vif=.006)')
# axe chrome : rondelles pleines, trou cache
r('q([(-3.20, r - .03), (-3.20, .87), (-3.12, .97), (-2.92, .97), (-2.92, r - .03)], 30, "mastic_creme", ferme=True) ', 'q([(-3.20, 0), (-3.20, .87), (-3.12, .97), (-2.92, .97), (-2.92, 0)], 32, "mastic_creme") ')
r('q([(-3.284, r + .012), (-3.284, .64), (-3.18, .64), (-3.18, r + .012)], 18, "acier_sombre", ferme=True)', 'q([(-3.284, 0), (-3.284, .64), (-3.18, .64), (-3.18, 0)], 24, "acier_sombre")')
r('q([(-4.42, r - .10), (-4.42, .64), (-4.314, .64), (-4.314, r - .10)], 18, "acier_sombre", ferme=True)', 'q([(-4.42, 0), (-4.42, .64), (-4.314, .64), (-4.314, 0)], 24, "acier_sombre")')
r('q([(-4.54, .39), (-4.54, .81), (-4.51, .84), (-4.41, .84), (-4.41, .39)], 30, "visserie", ferme=True)', 'q([(-4.54, 0), (-4.54, .81), (-4.51, .84), (-4.41, .84), (-4.41, 0)], 32, "visserie")')
# arret d'axe, butees, boulons, raccord
r('revolution([(-.012, .13), (-.012, .285), (.040, .285), (.045, .13)], 18, n, ferme=True)', 'rond(-.012, .042, .285, 18, n)')
r('(revolution([(-.01, .10), (-.01, .235), (.048, .23), (.048, .10)], 16, n, ferme=True) + six_pans(.375, .165, fin=n, z0=.043) + revolution([(-.62, 0), (-.62, .11), (.06, .11)], 8, n)).T(M)', '(rond(-.01, .048, .235, 16, n) + six_pans(.375, .165, fin=n, z0=.043) + revolution([(-.62, 0), (-.62, .11), (.06, .11), (.06, 0)], 8, n)).T(M)')
r('ron = revolution([(-.012, .15), (-.012, .30), (.048, .295), (.048, .15)], 16, n, ferme=True)', 'ron = rond(-.012, .048, .30, 18, n)')
r('(-2 * X_BRAS - .40, .148), (.06, .148)], 10, n)).T(G)', '(-2 * X_BRAS - .40, .148), (.06, .148), (.06, 0)], 10, n)).T(G)')
r('r2 = revolution([(-.012, .11), (-.012, .235), (.035, .235), (.035, .11)], 14, v, ferme=True)', 'r2 = rond(-.012, .035, .235, 16, v)')
r('revolution([(2.0, .215), (2.36, .215), (2.36, .0)], 12, "acier_nu")', 'revolution([(2.0, 0), (2.0, .215), (2.36, .215), (2.36, .0)], 12, "acier_nu")')
r('revolution([(2.46, .155), (2.50, .172), (2.62, .172), (2.65, .15), (2.65, 0)], 14, rg)', 'revolution([(2.46, 0), (2.46, .155), (2.50, .172), (2.62, .172), (2.65, .15), (2.65, 0)], 14, rg)')
r('revolution([(.07, .095), (.12, .105),', 'revolution([(.07, 0), (.07, .095), (.12, .105),')
r('''    def d(p, nom, libelle, ref, ecl=(0, 0, 0), **k): return dict(p=p.T(K.T2H) if isinstance(p, Piece) else p, nom=nom,''', '''    def d(p, nom, libelle, ref, ecl=(0, 0, 0), lisse=35.0, **k): return dict(p=objet(net(p).T(K.T2H), nom, angle=lisse) if isinstance(p, Piece) else p, nom=nom,''')
r('"Deux cordons de mastic crème qui encadrent le manchon des oreilles", "[P]", niv=2)', '"Deux cordons de mastic crème qui encadrent le manchon des oreilles", "[P]", lisse=75.0, niv=2)')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
