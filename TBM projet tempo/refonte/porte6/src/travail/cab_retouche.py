f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_cabine.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('import importlib, importlib.util, math, os, sys','import copy, importlib, importlib.util, math, os, sys')
r('CREME, NOIR, GRIS, JONC = "garniture_claire",','CREME, NOIR, GRIS, JONC = "z_sable",')
r('PAS, MAILLE = 22.0, (18.0, 90.0)       # serre suivant s, ou S est courbe','PAS, MAILLE = 24.0, (18.0, 130.0)      # serre suivant s, ou S est courbe\nLUMINANCE = {"TBM960_LAMPE_CABINE": 220.0}          # cd/m2, a reporter dans LAMPES de exporter_fus.py (il ecrit 4000 ; cahier : 150 a 300)')
# ---- stations
r('def tri(L): return sum(m.nb for m, _ in L)\n','''def tri(L): return sum(m.nb for m, _ in L)


ANGLE, CORDE, MINI, PENTE = 3.85, .09, 1.2, .5          # contours : degres et fleche (mm) au plus entre deux points, plus petit segment (mm), grossissement du pas en sortant d'un arrondi
_sta = {}
def stations(c, pas=None):
    """abscisses (mm) le long d'une courbe : memes limites que Courbe.stations (4 degres, 0,1 mm), mais le pas regrandit des la sortie d'un arrondi. L'original resserre toute la longueur `pas` autour de chaque coin : 725 points au lieu de 430 sur une garniture haute"""
    pas = PAS if pas is None else pas; k_ = (id(c), pas)
    if k_ in _sta: return _sta[k_][1]
    L = c.longueur_mm; n = max(24, int(L / .5)); x = np.linspace(0, L, n + 1); P = c.p(x); i = np.arange(n + 1); h = 3
    av, ar = ((i + h) % n, (i - h) % n) if c.ferme else (np.minimum(i + h, n), np.maximum(i - h, 0)); u, v = P[av] - P[i], P[i] - P[ar]; lu, lv = np.linalg.norm(u, axis=1), np.linalg.norm(v, axis=1); k = np.arccos(np.clip((u * v).sum(1) / np.maximum(lu * lv, 1e-12), -1, 1)) / np.maximum((lu + lv) / 2 * IN, 1e-6); k[(lu < 1e-9) | (lv < 1e-9)] = 0
    k = np.convolve(np.r_[k[-6:-1], k, k[1:6]] if c.ferme else np.pad(k, 5, mode="edge"), np.ones(11) / 11, "valid"); d = np.maximum(np.minimum(np.minimum(pas, math.radians(ANGLE) / np.maximum(k, 1e-9)), np.sqrt(8 * CORDE / np.maximum(k, 1e-9))), MINI)
    D, X = (np.r_[d[:-1], d[:-1], d], np.r_[x[:-1] - L, x[:-1], x + L]) if c.ferme else (d, x); D = np.minimum.accumulate(D - PENTE * X) + PENTE * X; D = (np.minimum.accumulate((D + PENTE * X)[::-1])[::-1]) - PENTE * X; d = D[n:2 * n + 1] if c.ferme else D
    y = np.r_[0, np.cumsum((1 / d[1:] + 1 / d[:-1]) / 2 * np.diff(x))]; m = max(4, int(math.ceil(y[-1] - 1e-6))); s = np.interp(np.linspace(0, y[-1], m + 1), y, x); s = s[:-1] if c.ferme else s; _sta[k_] = (c, s); return s


def souple(c, pas=None):
    """la meme courbe, dont panneau() et balayage() prennent les points de stations()"""
    c = copy.copy(K.C(c)); c0 = K.C(c); c.stations = lambda p=None, *a, **k: stations(c0, PAS if p is None else p); return c


def panneau(ext, trous=(), **k): return K.panneau(souple(ext), [souple(t) for t in trous], **k)
''')
s=s.replace('c = copy.copy(K.C(c)); c0 = K.C(c);','c0 = K.C(c); c = copy.copy(c0);')
r('K.balayage(c, [(-w, -prof - 1.6), (0, -prof), (w, -prof - 1.6)], pas, vive=80, l=c.stations(pas, 10.0, .9) if l is None else l), JONC)','K.balayage(c, [(-w, -prof - 1.6), (0, -prof), (w, -prof - 1.6)], pas, vive=80, l=stations(c, pas) if l is None else l), JONC)')
r('def rond(q, r_mm, n=40):','def rond(q, r_mm, n=360):')
r('def _polygone(P, R, n=7):','def _polygone(P, R, n=60):')
# garnitures
r('return [(K.panneau(ext, tr, bord_trous_mm','return [(panneau(ext, tr, bord_trous_mm')
r('return [(K.panneau(t.decale(-.75), (), bord_mm=1.0, retombee_mm=5.0, garde_mm=0.0, n_arc=1, pas_mm=22.0, maille_mm=(60, 90)), CREME), jonc(t, prof=1.6)]','return [(panneau(t.decale(-.75), (), bord_mm=1.0, retombee_mm=5.0, garde_mm=0.0, n_arc=1, pas_mm=PAS, maille_mm=(60, 110)), CREME), jonc(t, prof=1.6)]')
r('return [(K.panneau(contour_plafond(), (), bord_mm=1.5, retombee_mm=RETOMBEE, garde_mm=0.0, n_arc=1, pas_mm=40.0, maille_mm=(24.0, 120.0)), CREME)]','return [(panneau(contour_plafond(), (), bord_mm=1.5, retombee_mm=RETOMBEE, garde_mm=0.0, n_arc=1, pas_mm=40.0, maille_mm=(24.0, 170.0)), CREME)]')
r('m = K.panneau(h, [K.C("R2"), loge()]','m = panneau(h, [K.C("R2"), loge()]')
r('ra = dict(bord_mm=1.5, garde_mm=0.0, n_arc=2, pas_mm=PAS, maille_mm=MAILLE); m =','ra = dict(bord_mm=1.5, garde_mm=0.0, n_arc=1, pas_mm=PAS, maille_mm=MAILLE); m =')
r('dos = K.panneau(','dos = panneau('); r('pas_mm=45.0, maille_mm=(120, 160), e_mm=-4.0','pas_mm=45.0, maille_mm=(120, 200), e_mm=-4.0')
r('m = K.panneau(b, (), bord_mm=3.0, retombee_mm=6.0','m = panneau(b, (), bord_mm=3.0, retombee_mm=6.0')
r('K.balayage(lo, [(-.02, -8.0), (0, 0)], 20.0, retourne=False)','K.balayage(lo, [(-.02, -8.0), (0, 0)], l=stations(lo), retourne=False)')
# hublots
r('c = K.C(h); l = c.stations(PAS); q, n = c.a(l), c.normale(l); g = K.verre(h)','c = K.C(h); l = stations(c); q, n = c.a(l), c.normale(l); g = K.verre(h)')
r('def geo_hublot(h, rangs=6):','def geo_hublot(h, rangs=5):')
r('c = K.Courbe(r, True); r = r[::2]; w =','c = K.Courbe(r, True); w =')
r('pr = [(-1.0, -1.5), (.4, .9), (2.8, .9), (3.8, -2.0)]','pr = [(-1.0, -1.5), (1.5, 1.0), (3.8, -2.0)]')
r('K.point(r, E_VITRE - 1.8), K.exterieur(b + nb * 2.0, 20.0), K.exterieur(b - nb * 1.0, 10.5)','K.point(r, E_VITRE - 1.8), K.exterieur(b - nb * 1.0, 10.5)')
r('f = lambda e: K.panneau(c, (),','f = lambda e: panneau(c, (),')
r('t = np.linspace(0, math.pi / 2, 5); X = [(49.0, 0)]','t = np.linspace(0, math.pi / 2, 24); X = [(49.0, 0)]')
r('return [(K.Maille(V, N, F, u), "ecran")] + grille(np.stack([K.point(Q, E_VITRE - .4), K.point(Q, E_VITRE - 1.4)]), "ecran", dehors=V[m]), qb, v','return [(K.Maille(V, N, F, u), "ecran")], qb, v')
r('V, N = K.point(f, E_VITRE - .4), K.normale(f); u =','V, N = K.point(f, E_VITRE - .8), K.normale(f); u =')          # 0,4 mm devant la vitre
r('M = pose(qb, E_VITRE - .5, haut=(0, 0, c))','M = pose(qb, E_VITRE - .8, haut=(0, 0, c))')
# lumieres
r('[(-3.6, -1.0), (-3.4, .4), (-2.0, 1.1), (0, 1.35), (2.0, 1.1), (3.4, .4), (3.6, -1.0)], 90.0,','[(-3.6, -1.0), (-2.6, .8), (0, 1.35), (2.6, .8), (3.6, -1.0)], 120.0,')
r('[(R_BOUCHE + .02, -.02), (R_BOUCHE + .05, .075), (R_BOUCHE + .13, .095), (R_ANNEAU - .03, .06), (R_ANNEAU, -.05)], 32, "eclairage")','[(R_BOUCHE, .06), (R_BOUCHE + .10, .095), (R_ANNEAU, -.04)], N_ROND, "eclairage")')
r('2.6), [(1.27, -.05), (1.25, .02), (.8, .05), (.02, .055)], 32, "eclairage")','2.6), [(1.27, -.05), (1.15, .035), (.02, .055)], N_ROND, "eclairage")')
r('[(1.03, .0), (1.01, .05), (.68, .12), (.02, .14)], 24, "eclairage")','[(1.03, .0), (.85, .10), (.02, .14)], N_ROND, "eclairage")')
r('R_BOUCHE, R_ANNEAU = 1.70, 1.93 ','N_ROND = 48                                         # facettes des ronds du plafond : fleche de 0,1 mm\nR_BOUCHE, R_ANNEAU = 1.70, 1.93 ')
r('def _tour(M, pr, n, fin):','''def bouche(M, r, fond=.06):
    """aerateur orientable, meme dessin que pieces_fus_cabine.bouche_air (anneau brosse, cuvette noire, buse inclinee a volet) ; bord a N_ROND facettes, sans les faces cachees derriere la garniture"""
    from geo import revolution, extrusion, rot
    B = M @ rot("X", 11) @ rot("Y", 8); q = revolution([(.02, r * .36), (.30, r * .36), (.38, r * .33), (.38, r * .27), (.15, r * .25), (.15, 0)], 24, "anodise_gris", fins=["anodise_gris"] * 3 + ["noir_mat"] * 2).T(B) + extrusion([(-r * .26, -.045), (r * .26, -.045), (r * .26, .045), (-r * .26, .045)], .12, .34, fin="anodise_gris").T(B)
    return q + revolution([(fond, r), (.15, r * .94), (.17, r * .80), (.11, r * .73), (.03, r * .70), (.03, 0)], N_ROND, "alu_brosse", fins=["alu_brosse"] * 3 + ["noir_satin"] * 2).T(M)


def _tour(M, pr, n, fin):''')
r('t = CA.bouche_air(pose(q_toit(s * x, a)), R_BOUCHE); b =','t = bouche(pose(q_toit(s * x, a)), R_BOUCHE); b =')
r('b += CA.bouche_air(pose(q_toit(s * 6.6, -242.8)), 1.70)','b += bouche(pose(q_toit(s * 6.6, -242.8)), 1.70, -.03)')
r('revolution([(-.25, 1.0), (-.25, 1.35), (.09, 1.35), (.15, 1.19), (.06, 1.0)], 26, "chrome", ferme=True)','revolution([(-.05, 1.35), (.09, 1.35), (.15, 1.19), (.06, 1.0)], N_ROND, "chrome")')
# arche a la teinte commune
r('p = CA.arche(); aj(','p = CA.arche(); p.m = [CREME if f == "garniture_claire" else f for f in p.m]; aj(')
# couture derriere l'issue
r('L.append((K.balayage(c, [(-12, -11.0), (0, -10.0), (12, -11.0)], 40.0, vive=80), NOIR))','L.append((K.balayage(c, [(-12, -11.0), (0, -10.0), (12, -11.0)], vive=80, l=stations(c, 40.0)), NOIR))')
open(f,"w",encoding="utf-8").write(s)
