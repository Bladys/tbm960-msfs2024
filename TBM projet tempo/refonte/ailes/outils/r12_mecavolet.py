# -*- coding: utf-8 -*-
"""mecanisme des volets : memes pieces, memes cotes, memes mouvements ; visserie taillee d'un bloc (fente et croix en vrai creux), contours allegés a .1 mm, pieces vues a moins de 3 % (fond de fente, derriere le longeron) a moins de cotes ; coque des carenages repartie selon sa courbure (quille ronde au lieu d'une arete a 44 degres)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
F = R + "/aile/pieces_aile_mecavolet.py"
change(F, neufs={
"hexa": '''def hexa(plat, h, tige_=0.0, fin="visserie", rondelle=0.0, d=None):
    """tete ou ecrou six pans ; rondelle : rayon ; tige_ : bout filete qui depasse ; dessous ouvert, contre la piece"""
    p = Piece(); e = 0.0
    if rondelle: p = p + rev([(-.3, rondelle), (1.0, rondelle), (1.0, 0)], 10, fin); e = .8
    p = p + (six_pans(plat * K, h * K, 0, fin, e * K) if FINESSE[0] >= 1 else ext([polaire(plat * .5774, 60 * i) for i in range(6)], e, e + h, fin=fin))
    if tige_: r = d or plat * .29; p = p + rev([(e + h - .5, r), (e + h + tige_, r * .82), (e + h + tige_, 0)], 7, fin)
    return p
''',
"crenele": '''def crenele(plat, h, r, fin="acier_usine", goup=True, rondelle=True):
    """ecrou a creneaux avec rondelle, bout filete et goupille fendue"""
    ro = plat * .47; ri = r + .1; hb = h * .62; e = 1.4 if rondelle else 0.0; fin_ = FINESSE[0] >= 1; p = ext([polaire(plat * .5774, 60 * i) for i in range(6)], e, e + (hb + .4 if fin_ else h), fin=fin)
    if rondelle: p = p + rev([(-.3, plat * .62), (e + .3, plat * .62), (e + .3, 0)], 12, "cadmium_jaune")
    for k in range(6 if fin_ else 0):      # creneau : dessus, dos, face et deux cotes ; pas de dessous
        a0, a1 = 60 * k + 9, 60 * k + 51; C = [polaire(ro, a0), polaire(ro, a1), polaire(ri - .6, a1), polaire(ri - .6, a0)]; V_ = [(x * K, y * K, z * K) for z in (e + hb, e + h) for x, y in C]; u = lambda i: (90 + V_[i][0] * 2 + k, V_[i][1] * 2 + V_[i][2]); Q = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; p = p + Piece().ajoute(V_, Q, [[u(i) for i in q] for q in Q], fin)
    p = p + rev([(e + hb - .5, r), (e + h + 1.2, r * .92), (e + h + 1.2, 0)], 8, fin)
    if goup and fin_: p = p + rev([(-ro * 1.12, 0), (-ro * 1.12, .85), (ro * 1.12, .85), (ro * 1.12, 0)], 4, "inox").T(FO.repere((0, 0, (e + (hb + h) / 2) * K), (1, 0, 0)))
    return p
''',
"fendue": '''def _taillee(r, h, bas, n, fin, lf, pf, fond="fond_vis"):
    """tete fendue d'un bloc, 3 n + 8 triangles : flanc, deux demi-lunes, parois et fond de la fente ; la fente suit X, dessous ouvert"""
    a = math.asin(min(.9, lf / 2 / r)); m = max(3, n // 2); A = [a + (math.pi - 2 * a) * k / m for k in range(m + 1)]; A = A + [t + math.pi for t in A]; N = len(A); V_ = [(r * math.cos(t) * K, r * math.sin(t) * K, z * K) for z in (h, bas, h - pf) for t in A]; T_, B, L = (lambda i: i % N), (lambda i: N + i % N), (lambda i: 2 * N + i % N)
    F = [(B(i), B(i + 1), T_(i + 1), T_(i)) for i in range(N) if i not in (m, N - 1)] + [(B(i), B(i + 1), L(i + 1), L(i)) for i in (m, N - 1)] + [tuple(range(m + 1)), tuple(range(m + 1, N))]; k = len(F); F += [(L(0), L(m), L(m + 1), L(N - 1)), (T_(0), T_(m), L(m), L(0)), (T_(m + 1), T_(N - 1), L(N - 1), L(m + 1))]
    return Piece().ajoute(V_, F, [[(V_[i][0] * (1.5 + V_[i][2] * 2) + (0 if q < k else .8), V_[i][1] * (1.5 + V_[i][2] * 2)) for i in f] if q >= N else [((A[i % N] + (6.2832 if i % N < f[0] % N else 0)) * r * K + 2, V_[i][2]) for i in f] for q, f in enumerate(F)], [fin] * k + [fond] * (len(F) - k))


def fendue(r, h=1.0, prof=3.0, fin="visserie", ang=0.0, lf=1.3, pf=.9, n=16):
    """vis fendue a tete cylindrique ou fraisee, a fleur de z = h"""
    return _taillee(r, h, -min(prof, .8), _nf(n), fin, lf, pf).T(rot("Z", ang))
''',
"croix": '''def croix(r, h=0.0, prof=2.6, fin="vis_peinte", ang=0.0, n=10, pf=1.5, fond="fond_vis"):
    """vis cruciforme, tete a z = h ; l'empreinte est un vrai creux qui descend en pointe a h - pf, comme sur une vis Phillips ; h > .5 : tete a peine bombee posee sur la peinture, sinon fraisee ; dessous ouvert"""
    l, w = r * .58, r * .17; v = w * 1.12; X = [(l, -w), (l, w), (v, v), (w, l), (-w, l), (-v, v), (-l, w), (-l, -w), (-v, -v), (-w, -l), (w, -l), (v, -v)]; C = rond(0, 0, r, _nf(n)); q = 1.07 if h > .5 else .9; V_ = [(x * K, y * K, h * K) for x, y in X] + [(0, 0, (h - pf) * K)]; F = [((i + 1) % 12, i, 12)[::-1] for i in range(12)]
    return (_face([C, X[::-1]], h, 1, fin) + _lac([(a * q, b * q) for a, b in C], h - min(prof, 1.6), C, h, 1, fin) + Piece().ajoute(V_, F, [[(V_[i][0] + 7, V_[i][1]) for i in f] for f in F], fond)).T(rot("Z", ang))
''',
"_nr": '''def _nr(r): return 6 if r < 3 else 8 if r < 5 else 12 if r < 9 else 16 if r < 15 else 26      # cotes d'un trou, selon son rayon


def _sobre(C, tol=.10):
    """contour ferme sans les points qui s'ecartent de moins de tol (mm) de la ligne : les grands arcs des rails ont deux fois trop de points"""
    P = np.array([q[:2] for q in C], float); n = len(P); i = 0; j = int(np.linalg.norm(P - P[0], axis=1).argmax()); G_ = {i, j}; pile = [(i, j), (j, n)]
    while pile:
        a, b = pile.pop(); A, B = P[a], P[b % n]; u = B - A; l = max(np.linalg.norm(u), 1e-9)
        if b - a < 2: continue
        d = np.abs((P[a + 1:b, 0] - A[0]) * u[1] - (P[a + 1:b, 1] - A[1]) * u[0]) / l; k = int(d.argmax())
        if d[k] > tol: G_.add(a + 1 + k); pile += [(a, a + 1 + k), (a + 1 + k, b)]
    return [tuple(P[k]) for k in sorted(G_)]
''',
"fente": '''def fente(r, h, fin="visserie", ang=0.0, lf=1.2, n=5):
    """petite vis a tete fendue, posee sur z = 0"""
    return _taillee(r, h, -.4, _nf(2 * n), fin, lf, min(h + .2, .9)).T(rot("Z", ang))
''',
"vis_carenage": '''def vis_carenage(ang): return croix(4.9, .8, 1.5, "acier_chaud", ang, 10, 1.1) + rev(CUVETTE, 14, "anodise_brun")      # [M] N101NX (vraie piece), N2PD, F-HAHF : cuvette de 17 mm gris-brun sombre, tete de 9 a 10 mm bronze fonce, a peine en retrait


def _repartie(P):
    """memes sections, colonnes reparties selon la courbure : la quille en V des moities mobiles tournait de 44 degres sur une seule arete, et les flancs plats portaient la moitie des colonnes. Bords hauts et ligne de quille gardes ; entre eux, spline sur la longueur de la section."""
    n, m = P.shape[:2]; jq = m // 2; d = np.diff(P, axis=1); l = np.linalg.norm(d, axis=2); w = l.sum(1); g = w > .45 * w.max(); a = np.unwrap(np.arctan2(d[..., 1], d[..., 2]), axis=1); c = np.abs(np.diff(a, axis=1))[g].mean(0); c = np.r_[0, c, 0]; x = np.r_[0, np.cumsum(l[g].mean(0))]; Q = np.empty_like(P); xn = []
    for i0, i1 in ((0, jq), (jq, m - 1)): e = (c[i0:i1] + c[i0 + 1:i1 + 1]) / 2 + .45 * np.diff(x[i0:i1 + 1]) / (x[i1] - x[i0]); f = np.r_[0, np.cumsum(e)]; z = np.interp(np.linspace(0, f[-1], i1 - i0 + 1), f, x[i0:i1 + 1]); xn += list(z if not xn else z[1:])
    for i in range(n):      # chaque section garde sa propre longueur : meme fraction de la course, spline de l'index
        s = np.r_[0, np.cumsum(l[i])]
        if s[-1] < 1e-6 or l[i].min() < 1e-6: Q[i] = np.stack([np.interp(xn, x, P[i, :, k]) for k in range(3)], 1); continue
        z = np.interp(xn, x, s); z[jq] = s[jq]; Q[i] = G.spline(s, P[i])(z)
    Q[:, [0, jq, -1]] = P[:, [0, jq, -1]]; return Q
'''}, textes=[
('rev = lambda P, n, fin, **o: revolution([(z * K, r * K) for z, r in P], n, fin, **o)', '''FINESSE = [1.0]                                                                       # 1 : piece vue de pres ; moins : au fond d'une fente ou derriere le longeron, vue a moins de 3 % dans tous les etats (refonte/ailes/mesures) : memes formes, moins de cotes, aretes sans chanfrein
def _nf(n): return n if FINESSE[0] >= 1 else max(6, round(n * FINESSE[0]))
def cachee(f, *a, fin=.62):
    FINESSE[0] = fin
    try: return f(*a)
    finally: FINESSE[0] = 1.0
rev = lambda P, n, fin, **o: revolution([(z * K, r * K) for z, r in P], _nf(n), fin, **o)'''),
('blo = lambda C, a, b, c=.8, fin="rail_creme", bas=0.0: FO.bloc(mil(C), a * K, b * K, c * K, fin, bas=bas * K)', 'blo = lambda C, a, b, c=.8, fin="rail_creme", bas=0.0: FO.bloc(mil(C), a * K, b * K, c * K, fin, bas=bas * K) if FINESSE[0] >= 1 else FO.bloc(mil(C), a * K, b * K, 0, fin)'),
('    p = Piece(); haut, bas = [_dec(C, -ch)], [_dec(C, -ch)]; dans =', '    C = [tuple(q[:2]) for q in C]; vif = ch <= 0 or FINESSE[0] < 1; p = Piece(); haut, bas = ([C], [C]) if vif else ([_dec(C, -ch)], [_dec(C, -ch)]); dans ='),
('    p = p + _lac(C, z0 + ch, C, z1 - ch, 1, fin_chant or fin) + _lac(C, z1 - ch, haut[0], z1, 1, fin) + _lac(bas[0], z0, C, z0 + ch, 1, fin)', '    p = p + (_lac(C, z0, C, z1, 1, fin_chant or fin) if vif else _lac(C, z0 + ch, C, z1 - ch, 1, fin_chant or fin) + _lac(C, z1 - ch, haut[0], z1, 1, fin) + _lac(bas[0], z0, C, z0 + ch, 1, fin))'),
('g0, g1 = V.GLISSE[k]; gl = R["glissiere"]; w =', 'g0, g1 = V.GLISSE[k]; gl = _sobre(R["glissiere"], .06); w ='),
('poches = [(_dec(c, 1.0) if k == "E" else c, cote, fond, contient.get(n, [])) for n, c in R["poches"].items()]', 'poches = [(_dec(_sobre(c), 1.0) if k == "E" else _sobre(c), cote, fond, contient.get(n, [])) for n, c in R["poches"].items()]'),
('    return plaque(R["contour"], z0, z1, trous, poches, [(R["bande"], 0)])', '    return plaque(_sobre(R["contour"]), z0, z1, trous, poches, [(_sobre(R["bande"], .06), 0)])'),
('R = V.RC; g0, g1 = V.GLISSE["C"]; gl = R["glissiere"]; w =', 'R = V.RC; g0, g1 = V.GLISSE["C"]; gl = _sobre(R["glissiere"], .06); w ='),
('po = [(c, 1, 1.5, []) for c in R["poches"].values()] + [(c, -1, -1.5, []) for c in R["poches"].values()]', 'po = [(_sobre(c), 1, 1.5, []) for c in R["poches"].values()] + [(_sobre(c), -1, -1.5, []) for c in R["poches"].values()]'),
('    return plaque(R["contour"], -6.0, 6.0, trous, po, [(R["bande"], 0)], conge=2.0).T(MR["C"])', '    return plaque(_sobre(R["contour"]), -6.0, 6.0, trous, po, [(_sobre(R["bande"], .06), 0)], conge=2.0).T(MR["C"])'),
('fin="bronze", n=16, jz=.4): return rev(', 'fin="bronze", n=14, jz=.4): return rev('),
('rev([(a - .5, 0), (a - .5, 1.9), (a + .3, 1.7), (a + .3, 0)], 6, "vis_noire")', 'rev([(a - .1, 1.9), (a + .3, 1.7), (a + .3, 0)], 6, "vis_noire")'),
('bal = lambda P, r, n=8, fin="gaine_noire", pas=11: FO.balaye(S(P, pas), r * K, n, fin, True).T(MV["E"])', 'bal = lambda P, r, n=8, fin="gaine_noire", pas=11: FO.balaye(S(P, pas if FINESSE[0] >= 1 else pas * 1.5), r * K, _nf(n), fin, True).T(MV["E"])'),
('G.PAS_VIS[k], x0, x1, 6, "vis_noire")', 'G.PAS_VIS[k], x0, x1, 5, "vis_noire")'),
('def _joint(z, sens, boulon=True, n=12, r=21.5):', 'def _joint(z, sens, boulon=True, n=11, r=21.5):'),
('p = rev([(0, 0), (0, rm - .8), (.8, rm), (23, rm), (23, 0)], n, CR).T(S)', 'p = rev([(0, 0), (0, rm - .8), (.8, rm), (23, rm)], n, CR).T(S)'),
('(45.5, g(13.4)), (58, min(12, r - .7)), (58, 0)], n, "joint_caoutchouc")', '(45.5, g(13.4)), (58, min(12, r - .7)), (58, 9)], n, "joint_caoutchouc")'),
('p = p + rev([(19, 0), (19, g(12.4)), (22.6, g(20))', 'p = p + rev([(19, 9), (19, g(12.4)), (22.6, g(20))'),
('rev([(z0 + 54, 0), (z0 + 54, r), (z1 - 54, r), (z1 - 54, 0)], 8 if i == 0 else 16, "bielle_alu")', 'rev([(z0 + 54, r), (z1 - 54, r)], 8 if i == 0 else 14, "bielle_alu")'),
('r = G.R_BIELLE * 25.4; z0, z1 = B_DEB[i], l - B_FIN[i]\n    p = _joint(z0, 1, i > 0, n=6 if i == 0 else 12,', 'r = G.R_BIELLE * 25.4; z0, z1 = B_DEB[i], l - B_FIN[i]\n    p = _joint(z0, 1, i > 0, n=6 if i == 0 else 11,'),
('_joint(z1, -1, i > 0, n=6 if i == 0 else 12,', '_joint(z1, -1, i > 0, n=6 if i == 0 else 11,'),
('C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 20); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 20)', 'C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 26); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 26)'),
('rev([(-16.6, 0), (-16.6, 13.6), (-15.8, 14.8), (-13.6, 14.8), (-13.6, 0)], 18, NOIR) + rev([(15.6, 0), (15.6, 14.6), (19.6, 14.6), (19.6, 0)], 18, NOIR)', 'rev([(-16.6, 0), (-16.6, 13.6), (-15.8, 14.8), (-13.6, 14.8)], 16, NOIR) + rev([(15.6, 14.6), (19.6, 14.6), (19.6, 0)], 16, NOIR)'),
('F = [(rond(3, ht - 23, 13.0, 18), None), (rond(-46 * f, 26, 11.0, 16), None), (rond(-26, 51, 7.0, 10), None), (rond(-74 * f, -14 * f, 10.0, 14), None), (T1, None), (T2, None), (rond(0, 0, 16.4, 12), None)] + ([(rond(-47.5, 6, 5.0, 8), None)] if j == 2 else [])', 'F = [(rond(3, ht - 23, 13.0, 16), None), (rond(-46 * f, 26, 11.0, 14), None), (rond(-26, 51, 7.0, 10), None), (rond(-74 * f, -14 * f, 10.0, 12), None), (_sobre(T1, .25), None), (_sobre(T2, .25), None), (rond(0, 0, 16.4, 12), None)] + ([(rond(-47.5, 6, 5.0, 8), None)] if j == 2 else [])'),
('    p = plaque(coins(C, 46), 16.3, 18.4, F, fin="aile_int_blanc", ch=.4)', '    p = plaque(coins(C, 46), 16.3, 18.4, F, fin="aile_int_blanc", ch=0)'),
('for x, y in H4: p = p + rev([(0, 3.1), (0, 7.4), (.9, 7.4), (.9, 3.1)], 14, "bronze", ferme=True)', 'for x, y in H4: p = p + rev([(0, 7.4), (.9, 7.4), (.9, 3.1)], 12, "bronze")'),
('J = FO.enveloppe([(-44, hs[0] - 1.2, 1.2), (30, hs[1] - 1.2, 1.2), (g[0], g[1], 12.0)], 24)', 'J = FO.enveloppe([(-44, hs[0] - 1.2, 1.2), (30, hs[1] - 1.2, 1.2), (g[0], g[1], 12.0)], 30)'),
('(-7.2, 14.1), (7.6, 14.1), (7.6, 5.6)], 18, "acier_usine", ferme=True)', '(-7.2, 14.1), (7.6, 14.1), (7.6, 5.6)], 16, "acier_usine", ferme=True)'),
('p = p + plaque(C, 7.1, 9.6, [(rond(0, 0, 9.6, 18), None)], fin="acier_nu", ch=.5)', 'p = p + plaque(C, 7.1, 9.6, [(rond(0, 0, 9.6, 14), None)], fin="acier_nu", ch=.5)'),
('mob = moitie == "mobile"; base = coque(k, moitie); P = _evase(base, k, mob)', 'mob = moitie == "mobile"; base = _repartie(coque(k, moitie)); P = _evase(base, k, mob)'),
('add(chariot("I", 2340)', 'add(chariot("I", 1750)'), ('add(chariot("E", 2000)', 'add(chariot("E", 1500)'), ('add(_corps(k, 1100)', 'add(_corps(k, 700)'),
('leger(_habille(k), "MVOLET_VERIN_" + k, 46)', 'leger(cachee(_habille, k), "MVOLET_VERIN_" + k, 46)'),
('leger(support(k), "MVOLET_SUPPORT_" + k)', 'leger(cachee(support, k), "MVOLET_SUPPORT_" + k)'),
('leger(chapes(), "MVOLET_CHAPES")', 'leger(cachee(chapes), "MVOLET_CHAPES")'),
('leger(attaches_c(), "MVOLET_ATTACHES_C")', 'leger(cachee(attaches_c), "MVOLET_ATTACHES_C")'),
('leger(arbre(k), "MVOLET_ARBRE_" + k)', 'leger(cachee(arbre, k), "MVOLET_ARBRE_" + k)'),
('leger(sortie(), "MVOLET_SORTIE")', 'leger(cachee(sortie), "MVOLET_SORTIE")'),
('leger(accouplement(), "MVOLET_ACCOUPLEMENT")', 'leger(cachee(accouplement), "MVOLET_ACCOUPLEMENT")'),
], essai=essai)
change(R + "/aile/dessins_aile_mecavolet.py", textes=[
("film transparent de 63 x 70 mm au contour à peine visible, cric stylisé", "film transparent sans contour visible ([M] N961PG : la marque orange, sans carré autour), cric stylisé"),
("t = Toile(63, 70, 8, JAUNE + (0,)); t.d.rounded_rectangle([.6 * t.k, .6 * t.k, 62.4 * t.k, 69.4 * t.k], 2.6 * t.k, fill=(214, 208, 190, 12), outline=(190, 176, 138, 84), width=round(.32 * t.k))", "t = Toile(63, 70, 8, JAUNE + (0,))")], essai=essai)
