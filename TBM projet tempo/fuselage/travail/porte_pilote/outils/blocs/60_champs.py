# ================================================================== champs
# Les trois garnitures sont des volumes : distance signee en pouces dans H, a partir du relief ; C.coule en fait des maillages.
def i2(a, b, r):
    """intersection a arete arrondie (r peut etre un tableau)"""
    r = np.maximum(r, 1e-6); return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))


def u2(a, b, r): return -i2(-a, -b, r)


def c2(a, b, c):
    """intersection a chanfrein : c, retrait du chanfrein sur chaque face"""
    return np.maximum(np.maximum(a, b), (a + b + c) * .70710678)


Y_CH = {"av": 4.50, "ar": 9.40}; E_CH = {"av": -1.50, "ar": -1.98}                    # sur le chant, la partie claire descend plus bas que sur la face [M] n330kt_ml_pil, t980_pilote_z
_HA = np.array([(-d, e) for e, d in HA[:9]])
YT = [(-141.6, 3.08), (-140.66, 3.25), (-135.9, 4.12), (-133.9, 4.45), (-130.7, 5.0), (-129.5, 5.05), (-128.3, 4.88), (-127.1, 4.52), (-125.9, 4.06), (-124.9, 3.70), (-124.2, 3.60), (-123.2, 3.70), (-122.1, 3.74), (-121.0, 3.68), (-120.0, 3.64), (-119.2, 3.85), (-118.6, 4.3), (-115.0, 5.2)]                # dessus de l'accoudoir au bord (a, y) [O] figure du manuel [M] couture relevee sur t980_pilote_z et hls_vyb
YB = [(-141.6, 1.0), (-139.9, 1.26), (-134.6, 2.25), (-132.75, 2.70), (-131.4, 2.84), (-130.2, 2.74), (-129.2, 2.28), (-128.3, 1.66), (-127.3, 1.16), (-126.5, .90), (-125.7, .62), (-124.8, .35), (-122.1, .29), (-119.5, .33), (-116.6, .45), (-113.0, .5)]                                          # dessous de l'accoudoir
_AF = np.arange(-150.0, -110.0, .05); _YT, _YB = pch(_AF, YT), pch(_AF, YB)
CREUX = [(-142.9, 9.45), (-143.3, 13.0), (-113.5, 13.0), (-113.5, .78), (-125.4, .78), (-127.0, 1.42), (-129.4, 2.66), (-131.4, 3.12), (-133.0, 2.96), (-139.9, 1.55), (-140.6, 3.25)]                                  # creux ou se logent levier, bouton et accoudoir ; en haut il est ferme par un talus
POCHE = [(-139.95, 1.9), (-139.75, .6), (-139.2, -.33), (-138.2, -1.71), (-137.0, -2.5), (-135.7, -2.73), (-134.9, -2.73), (-133.9, -2.3), (-132.5, -.92), (-131.5, -.49), (-127.1, -.49), (-126.75, -.2), (-126.75, 1.28), (-129.3, 2.62), (-131.4, 3.12), (-133.0, 2.96)]
def chaikin(p, n=2):
    """arrondit les coins d'un polygone ferme"""
    p = np.asarray(p, float)
    for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([.75 * p + .25 * q, .25 * p + .75 * q], 1).reshape(-1, 2)
    return p


_G = {"creux": C._polygone([tuple(v) for v in CREUX]), "poche": C._polygone([tuple(v) for v in chaikin(POCHE)]), "acc": C._polygone([(-142.9, 9.45), (-143.3, 13.0), (-113.5, 13.0), (-113.5, -.8), (-138.93, -.8), (-139.9, 1.55), (-140.6, 3.25)])}
A_MP = -125.22                                                                       # renfoncement du marchepied : paroi arriere [M] n330kt_ml_pil


def x_mp(y, a):
    """face du panneau sous l'accoudoir : son bord avant croise entre t980_pilote_z et n330kt_ml_pil ; elle rentre ensuite pour degager le marchepied replie"""
    v = 22.2 - .062 * (y + 3.5); return v + (np.maximum(22.72, v + .30) - v) * (1 - lisse_(a, -119.5, -117.2))
NEZ_P, NEZ_N = np.array([22.12, 5.6, -119.3]), _n([-.45, .10, -.88])                    # bouche d'air au bout de l'accoudoir [M]
M_NEZ = np.eye(4); M_NEZ[:3, 0] = _n(np.cross([0, 1.0, 0], NEZ_N)); M_NEZ[:3, 2] = NEZ_N; M_NEZ[:3, 1] = np.cross(NEZ_N, M_NEZ[:3, 0]); M_NEZ[:3, 3] = NEZ_P


def f_av(P): return (P[:, 2] + 117.75 + (5.0 - P[:, 1]) * .36 + .50 * np.clip(P[:, 0] - 20.6, -1.0, 2.2)) * .86          # bout avant de l'accoudoir : plan parallele a la langue de la bouche d'air [M] fente sombre de n330kt_ml_pil


def lim_face(a): return np.interp(a, [-150.0, -135.3, -127.9, -127.1, -126.0, -123.0, -118.75, -117.5, -116.6, -110.0], [10.65, 10.65, 9.42, 9.20, 8.95, 8.39, 7.61, 7.37, 7.08, 6.9])


def vers_clair(P, r):
    """distance a la limite clair / fonce, positive du cote clair"""
    a, y, e = P[:, 2], P[:, 1], r[3]; av = a > -130; return np.maximum((y - lim_face(a)) * .985, -i2(np.where(av, Y_CH["av"], Y_CH["ar"]) - y, np.where(av, E_CH["av"], E_CH["ar"]) - e, .22))


R_LIN = .35                                                                          # arrondi du chant contre le passage du linteau


def tronc(r, clair):
    """chant et face de la garniture : (chant, face, dos), positifs dehors"""
    d, e, D, db = r[2], r[3], r[10], r[11]; eb, p = (r[5], r[7]) if clair else (r[6], r[8]); ch = (e - eb + p * (db - d)) / np.sqrt(1 + p * p)
    if clair: a = np.where(-d < 2.79, np.minimum(np.interp(-d, _HA[:, 0], _HA[:, 1]) - .16, np.maximum(-d - 2.26, -.2)), -d - 2.26); ch = i2(ch, e - (a * (1 - r[13]) + np.maximum(-.93 * d - 1.49, -.2) * r[13]), R_LIN)          # passe sous l'habillage du haut de la baie, et sous son linteau quand la porte s'ouvre
    return ch, D - d, d - db


TROUS_HAUT, TROUS_BAS, TROUS_ACC, BOSSE_BAS = [], [], [], []                          # evidements des trois garnitures et portee plane de l'anneau, remplis par trous_()


def fente_(M, l, h, prof, r=None):
    """evidement oblong ou rectangulaire (coins r) de l par h, d'axe Z du repere M, jusqu'a prof sous son origine"""
    r = h / 2 if r is None else r

    def g(P):
        q = (P - M[:3, 3]) @ M[:3, :3]; a, b = np.abs(q[:, 0]) - l / 2 + r, np.abs(q[:, 1]) - h / 2 + r; return np.maximum(np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r, -prof - q[:, 2])
    return g


# poignee de maintien, dans son repere : q le long du montant oblique, v en travers, d sous la peau [O] figure du manuel [M] t980_pilote_z, hahf_pilote, n960dh_pilote
D_HP = 1.86                                                                          # son bord libre, sous la peau : croise entre les trois photos (d -1,8 a -1,95)
R_HP = [(-1.86, .34), (-2.10, .25), (-2.35, .16), (-2.60, .085), (-2.85, .05), (-3.10, .03)]                    # relief sur la paroi, du bord libre a l'arete de la face
OUV_HP = np.array([(-.17, -1.93), (-.15, -1.83), (-.09, -1.70), (.05, -1.57), (.30, -1.45), (.70, -1.36), (1.2, -1.32), (1.8, -1.32), (2.3, -1.34), (2.65, -1.39), (2.87, -1.49), (2.97, -1.63), (3.0, -1.78), (3.0, -1.93)])          # bord (q, d) de l'ouverture en amande ou passent les doigts, du haut au bas [M] trois photos
V_HP = -3.5                                                                          # rien au-dela en travers du montant : c'est l'autre cote de la glace
_t = np.gradient(OUV_HP, axis=0); _t /= np.linalg.norm(_t, axis=1, keepdims=True); OUV_N = np.stack([-_t[:, 1], _t[:, 0]], 1); OUV_N *= np.sign(((OUV_HP - [1.4, -1.75]) * OUV_N).sum(1))[:, None]          # vers l'exterieur de l'ouverture
_OUV = C._polygone([tuple(p) for p in np.r_[OUV_HP + OUV_N * np.minimum(.045, .012 * np.arange(len(OUV_HP)))[:, None], [(3.0, -1.95), (-.17, -1.95)]]])


FENTE_AIR = np.array([(23.62, 13.13, -118.22), (23.72, 12.82, -118.19), (23.84, 12.37, -118.25), (23.92, 11.93, -118.42), (24.0, 11.52, -118.69), (24.08, 11.10, -119.01), (24.145, 10.76, -119.32), (24.17, 10.50, -119.62)])          # fente courbe du montant avant de l'embrasure [M] t980_pilote_z [P] poignee_porte_pilote, n964bl_46_pilote


def paroi(r):
    """distance signee a la paroi de l'embrasure, positive du cote de la glace"""
    p = -r[4]; i = np.nonzero((np.abs(r[4]) < 3.2) & (r[2] < -.4) & (r[2] > -5.0))[0]
    if len(i): p[i] = paroi5(r[:2, i].T, r[2, i], r[12, i])
    return p


_AIR = [None]


def ligne_air():
    """ligne de la fente courbe, posee exactement sur la paroi de l'embrasure, et normales de la paroi"""
    if _AIR[0] is None:
        A = FENTE_AIR.copy(); n = lambda A: _n2(np.stack([paroi(REL(A + v)) - paroi(REL(A - v)) for v in np.eye(3) * .05], 1))
        for _ in range(4): A = A - paroi(REL(A))[:, None] * n(A)
        _AIR[0] = (A, n(A))
    return _AIR[0]


def _n2(v): return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)


def fente_air(P, q, l=.13, prof=.15):
    """logement de la fente courbe et de sa bague : largeur 2 l autour de sa ligne, prof sous la paroi"""
    f = np.full(len(P), 9.0); k = np.nonzero(np.abs(P - [24.0, 11.8, -118.6]).max(1) < 1.8)[0]
    if len(k):
        L = ligne_air()[0]; A, E = L[:-1], np.diff(L, axis=0); d2 = np.full(len(k), 99.0)
        for a, e in zip(A, E): t = np.clip(((P[k] - a) @ e) / (e @ e), 0, 1); d2 = np.minimum(d2, ((P[k] - a - t[:, None] * e) ** 2).sum(1))
        f[k] = np.maximum(np.sqrt(np.maximum(d2 - q[k] ** 2, 0)) - l, -prof - q[k])
    return f


def qv(P): a, y = P[:, 2] + 129.2, P[:, 1] - 22.2; return a * .809 - y * .588, a * .588 + y * .809          # repere de la poignee de maintien : q le long du montant oblique, v en travers


def f_ouv(P, r, p):
    """ouverture en amande sous le bord de la poignee de maintien ; p : distance a la paroi"""
    q, v = qv(P); return np.maximum(np.maximum(_OUV(np.stack([q, r[2]], 1)), V_HP - v), -p - .30)


def f_haut(P, nu=0):
    """garniture claire ; nu = 1 : sans ses fentes ; nu = 2 : sans la coupe de la limite clair / fonce non plus"""
    r = REL(P); d, w, pw, D = r[2], r[4], r[9], r[10]; ch, fa, dos = tronc(r, True); f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.55, .32])); q = paroi(r)
    a = P[:, 2]; ap = lisse_(a, -142.0, -140.6) * (1 - lisse_(a, -120.4, -119.2)) * (1 - lisse_(np.abs(P[:, 1] - 9.98 - .184 * (-121.0 - a)), .8, 1.3)); h = f_ouv(P, r, q); f = i2(f, q, np.clip((-2.72 - D) * .8, .05, np.interp(a, [-142.6, -141.0], [.36, .20])) * (1 - ap) + .11 * ap)          # crete de l'appui plus vive que le reste du tour
    f = i2(f, np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - pw) - .573 * w + .819 * d, 1.22 - w), -q - .20), .03)                    # bord franc sur la collerette de l'encadrement ; au-dela, une peau de .2 in l'habille jusqu'a la glace
    f = i2(f, np.minimum(d - r[12], 1.22 - w), .02); f = f if nu else i2(i2(f, -h, .02), -fente_air(P, q), .02); f = np.maximum(f, dos); f = f if nu == 2 else i2(f, .0175 - vers_clair(P, r), .05)
    for g in (() if nu else TROUS_HAUT): f = i2(f, -g(P), .02)
    return f


def x_fond(a): return np.interp(a, [-141.0, -136.0, -132.4, -125.0, -116.0], [24.05, 23.92, 23.74, 23.66, 23.45])                     # paroi du creux [M] rosace et arcs rouges vus sur trois photos


def f_creux(P):
    """creux : paroi verticale, talus qui descend du bandeau vers elle [M] pli et arcs rouges croises entre t980_pilote_z, n330kt_ml_pil et hls_vyb"""
    x, y, a = P.T; xf, xh, yh = x_fond(a), np.interp(a, [-141.0, -132.0, -127.0, -122.0, -118.5], [23.0, 22.95, 22.87, 22.6, 22.3]), lim_face(a) + .05; h = xf - xh
    ta = ((y - yh) * h + (x - xh) * 1.20) / np.sqrt(h * h + 1.44); return i2(i2(np.maximum(_G["creux"](P[:, [2, 1]]) + .28 * (x - 21.0) - .25, ta), x - xf, .45), f_av(P) - .07, .05)


def f_poche(P): x, y, a = P.T; return i2(_G["poche"](P[:, [2, 1]]) + .05 * (x - 20.5), x - 24.35, .40)


def f_marche(P):
    """renfoncement ou se replie le marchepied, sous l'accoudoir, et cavite de la plaque argentee"""
    x, y, a = P.T; yb = np.interp(a, [-120.5, -119.7], [.62, .45]); g = i2(i2(A_MP - a, x - x_mp(y, a), .14), y - yb, .02); lv = -3.44 - .035 * (a + 125.0); c = i2(i2(i2(A_MP - a, y - yb, .05), i2(a + 119.1 + .173 * y, lv - y, .42), .02), x - 24.60, .15); return np.minimum(g, c)


def f_palette(P):
    """entaille sous le renfoncement : la palette du marchepied replie y passe"""
    x, y, a = P.T; return np.maximum(np.maximum(np.abs(a + 121.2) - 2.12, y + 9.84), 21.12 - x)


CH_BAS = .07                                                                         # chanfrein des evidements de la partie foncee


def f_bas(P, nu=0):
    """garniture foncee ; nu = 1 : sans les fentes ; 2 : sans la coupe de la limite non plus ; 3, 4, 5, 6 : arretee avant le creux, la poche, le renfoncement, les logements"""
    r = REL(P); ch, fa, dos = tronc(r, False); f = i2(ch, fa, np.interp(P[:, 2], [-126.0, -120.0], [.38, .22]))
    for g in BOSSE_BAS: f = u2(f, g(P), .25)
    f = np.maximum(f, dos); f = f if nu == 2 else i2(f, .0175 + vers_clair(P, r), .05)
    for k, g in ((3, f_creux), (4, f_poche), (5, f_marche)):
        if nu == k: return f
        f = c2(f, -g(P), CH_BAS)
    if nu == 6: return f
    for g in LOGE_BAS + [f_palette]: f = np.maximum(f, -g(P))
    for g in (() if nu else TROUS_BAS): f = i2(f, -g(P), .02)
    return f


def loge_(o, R_, x):
    """logement rond d'une commande : axe x, centre o, rayon R_, fond a x"""
    return lambda P: np.maximum(np.hypot(P[:, 1] - o[1], P[:, 2] - o[2]) - R_, P[:, 0] - x)


LOGE_BAS = [loge_(MV.BOUTON, .62, 24.05), loge_(MV.INT, .64, x_fond(MV.INT[2]) + .28)]                    # logements du bouton et de l'axe du levier


_NZ = C._polygone([(1.42 * math.cos(v * RAD), 1.42 * math.sin(v * RAD)) for v in range(0, 181, 15)] + [(-1.50, -4.0), (2.0, -4.0)])


def AV_ACC(a): return np.interp(a, [-131.0, -125.0, -121.0, -119.8], [.10, .24, .24, .34])          # avancee de la joue de l'accoudoir sur la face


def bout_acc(P): return _G["acc"](P[:, [2, 1]]) + .28 * np.minimum(P[:, 0] - 21.0, 1.6) - .45          # bout arriere, contre la paroi du creux


def f_acc(P, nu=0):
    """accoudoir ; nu = 1 : sans les logements ; 2, 3, 4, 5 : arrete avant la joue, le dessous, le bout avant, le bout arriere"""
    r = REL(P); d, D = r[2], r[10]; x, y, a = P.T; q = (P - NEZ_P) @ M_NEZ[:3, :3]; nez = i2(_NZ(q[:, :2]), q[:, 2], .16); t = np.interp(a, [-128.5, -124.5], [.02, .20])
    f = u2((y - np.interp(a, _AF, _YT) - t * np.clip(x - 20.9, 0, 3.0)) * .97, nez, 1.15); 
    if nu == 2: return f
    f = c2(f, D - AV_ACC(a) - d, .13)
    if nu == 3: return f
    f = c2(f, np.interp(a, _AF, _YB) - y, .07)
    if nu == 4: return f
    f = c2(f, f_av(P), .06); f = np.maximum(f, x - x_fond(a) - .14)
    if nu == 5: return f
    f = c2(f, bout_acc(P), .05)
    for g in (() if nu else TROUS_ACC): f = i2(f, -g(P), .02)
    return f


def pose_sur(f, o, v, t1=12.0):
    """premier point de la surface f = 0 sur le rayon o + t v (o dehors) et normale sortante."""
    o, v = np.asarray(o, float), _n(v); t = np.arange(0, t1, .02); d = f(o + t[:, None] * v); i = np.nonzero(d <= 0)[0]
    if not len(i): raise SystemExit("porte_pilote : pose hors de la garniture %s" % (np.round(o, 2),))
    i = max(int(i[0]), 1); k = d[i - 1] / (d[i - 1] - d[i]); p = o + (t[i - 1] + .02 * k) * v; h = .02; g = np.array([f((p + e)[None])[0] - f((p - e)[None])[0] for e in np.eye(3) * h]); return p, _n(g)


def rep_sur(f, o, v, x=(0, 0, 1.0), t1=12.0):
    """repere pose sur la surface : Z = normale sortante, X = projection de x"""
    p, z = pose_sur(f, o, v, t1); return X.repere(p, z, x)


def rep_pene(n):
    """repere d'un pene : origine sur le chant, Z vers l'encadrement, X le long du contour, Y vers l'exterieur"""
    v = MV.PENES[n]; return X.repere(np.array(v["p"]), np.array(v["n"]), np.array(v["x"]))


# fentes des penes dans la garniture : (longueur, hauteur, profondeur, coins, decalage vers l'exterieur) [M] t980_pilote_z, n330kt_ml_pil, hahf_pilote, n960dh_pilote
FENTES = {"PP_PENE_AR": [(2.16, .80, .42, .09, 0.0), (2.10, .28, .90, .06, -.12)], "PP_PENE_HAUT": [(2.0, .34, .98, None, 0.0)], "PP_PENE_AV": [(2.0, .34, 1.05, None, 0.0)], "PP_PENE_BAS": [(1.72, .40, .86, None, 0.0)]}
TIR_L, TIR_H = 3.20, 1.10                                                            # tirette de l'accoudoir [M] hls_vyb
ENF_AN = .16                                                                         # l'anneau est enfonce dans la garniture : porte fermee, il vient au contact de l'anneau de l'encadrement
AN_R, AN_T = 1.375, .92                                                              # anneau blanc du bas : rayon exterieur, rayon du trou [M] n960dh_pilote, hahf_pilote, t980_pilote_z
_REP = {}


def trous_():
    """remplit une fois les listes d'evidements : fentes des penes, bouche d'air, tirette, anneau"""
    if _REP: return _REP
    M = sur_porte(f_bas, 27.45, -3.40); M = X.repere(M[:3, 3], sur_porte(f_bas, 29.0, -3.40)[:3, 2], M[:3, 0])          # l'anneau est dans le plan du pan arriere, au-dessus du coin
    c = [(k * AN_R * math.cos(v * RAD), k * AN_R * math.sin(v * RAD)) for k in (.55, .95) for v in range(0, 360, 20)]; z = np.arange(-.8, 1.2, .02); h = [z[(f_bas((M @ [x, y, 0, 1])[:3] + z[:, None] * M[:3, 2]) > -.02).argmax()] for x, y in c]; M[:3, 3] += M[:3, 2] * (float(np.percentile(h, 88)) - ENF_AN); _REP["anneau"] = M
    BOSSE_BAS.append(lambda P: (lambda q: i2(np.hypot(q[:, 0], q[:, 1]) - AN_R - .07, q[:, 2], .06))((P - M[:3, 3]) @ M[:3, :3])); TROUS_BAS.append(fente_(M, 2 * AN_T + .10, 2 * AN_T + .10, .20)); TROUS_BAS.append(fente_(M, 2 * AN_R + .06, 2 * AN_R + .06, 0.0))
    for n, L in FENTES.items():
        _REP[n] = rep_pene(n)
        for l, h, p, r, y in L: (TROUS_BAS if n.endswith("BAS") else TROUS_HAUT).append(fente_(_REP[n] @ tra(0, y, 0), l, h, p, r))
    _REP["tirette"] = rep_sur(f_acc, (22.05, 6.0, -122.30), (0, -1.0, 0), (.115, 0, 1.0)); TROUS_ACC.append(fente_(M_NEZ, 1.60, 1.60, .46)); TROUS_ACC.append(fente_(M_NEZ, 2.16, 2.16, .025)); TROUS_ACC.append(fente_(_REP["tirette"], TIR_L - .44, TIR_H - .30, .42, .05)); return _REP


def normale_paroi(P):
    """normale d'une paroi droite, du bord libre a l'arete de la face, en haut et le long du pan oblique ; et part de ces deux cotes en chaque point"""
    r = REL(P); q, d = r[:2].T, r[2]; n = len(d); t = np.stack([(q - S5[i]) @ T5[i] for i in range(5)], 1); dl = r[12]; p, W_ = tranche5(q, *(lambda e, R: (np.stack([e(i, t[:, i])[0] for i in range(5)], 1), [np.stack([e(i, np.full(n, v))[0] for i in range(5)], 1) for v in (-99.0, 99.0)], R))(*cotes5(d, dl, 2)))
    s = sum(W_[:, i] * (np.interp(t[:, i], TP[i][:, 0], TP[i][:, 2]) - LP[i]) / (3.30 + dl - FAC) for i in range(5)); b = _REL[0].lit2(_REL[0].t2, q).astype(float); m = W_ @ N5; return _n2(-m[:, :1] * b[:, 6:9] - m[:, 1:] * b[:, 9:12] - s[:, None] * b[:, 3:6]), W_[:, 2] + W_[:, 3]


def redresse(o, N_):
    """remplace, sur la paroi du haut et du pan oblique, les normales N_ (une par coin de face) par celles d'une paroi droite"""
    me = o.data; m = len(me.loops); F_ = np.empty(m, np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); R = VERS_BLENDER[:3, :3]; V = (V.reshape(-1, 3) / IN) @ R; N_ = (N_ @ R).reshape(-1, 3, 3)
    r = REL(V); sur = np.abs(paroi(r)) < .02; I = np.full(len(V), -1); I[sur] = np.arange(sur.sum()); A, z = normale_paroi(V[sur]); z = z * (r[2] < r[12] - .02)[sur]; f = np.abs(paroi(REL(V[F_].mean(1)))) < .08
    for c in range(3): j = I[F_[:, c]]; u = np.nonzero(f & (j >= 0))[0]; j = j[u]; u, j = (lambda g: (u[g], j[g]))((N_[u, c] * A[j]).sum(1) > .70); N_[u, c] = _n2(N_[u, c] * (1 - z[j, None]) + A[j] * z[j, None])
    return N_.reshape(-1, 3) @ R.T


def normales_(o, angle=34.0, apres=None):
    """normales des garnitures moulees : moyenne des faces voisines ponderee par leur aire et leur angle, coupee aux aretes plus vives que angle ; les grandes faces restent calmes a cote des conges"""
    me = o.data; m = len(me.loops); F_ = np.empty(m, np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); T_ = V[F_]; G = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); A = np.linalg.norm(G, axis=1); G = G / np.maximum(A, 1e-20)[:, None]
    e1, e2 = np.roll(T_, -1, 1) - T_, np.roll(T_, 1, 1) - T_; e1 /= np.maximum(np.linalg.norm(e1, axis=2, keepdims=True), 1e-20); e2 /= np.maximum(np.linalg.norm(e2, axis=2, keepdims=True), 1e-20); W_ = np.arccos(np.clip((e1 * e2).sum(2), -1, 1)) * A[:, None]
    E = {}; co = math.cos(angle * RAD); I, J = [], []
    for f, t in enumerate(F_.tolist()):
        for k in range(3):
            a, b = t[k], t[(k + 1) % 3]; c = (min(a, b), max(a, b)); u = (3 * f + k, 3 * f + (k + 1) % 3) if a < b else (3 * f + (k + 1) % 3, 3 * f + k)
            if c in E:
                g, w = E[c]
                if G[g] @ G[f] > co: I += w; J += u
            else: E[c] = (f, u)
    I, J, L = np.array(I), np.array(J), np.arange(m)
    for _ in range(60):
        q = np.minimum(L[I], L[J]); N_ = L.copy(); np.minimum.at(N_, I, q); np.minimum.at(N_, J, q)
        if (N_ == L).all(): break
        L = N_
    S_ = np.zeros((m, 3)); np.add.at(S_, L, (G[:, None] * W_[:, :, None]).reshape(-1, 3)); N_ = S_[L]; N_ = N_ / np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-30); N_ = apres(o, N_) if apres else N_; me.normals_split_custom_set(N_.tolist()); me.update(); return o


def creux_de(P, L):
    """distance aux parois des evidements de la liste L"""
    m = np.full(len(P), 9.0)
    for g in L: m = np.minimum(m, np.abs(g(P)))
    return m


def cache_haut(P):
    """points des faces cachees de la garniture claire : dos contre le caisson, dessous de la peau d'embrasure et collerette, tranche contre la partie foncee, fond des fentes des penes, qui est double"""
    r = REL(P); d, w = r[2], r[4]; ch, fa, dos = tronc(r, True); q = paroi(r); g = np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - r[9]) - .573 * w + .819 * d, 1.22 - w), -q - .20); l = .0175 - vers_clair(P, r)
    return (((np.abs(dos) < .05) | (np.abs(g) < .05) | (np.abs(l) < .05)) & (np.minimum(np.minimum(np.abs(ch), np.abs(fa)), np.abs(q)) > .05)) | ((creux_de(P, TROUS_HAUT) < .05) & (f_haut(P, 1) < -.07))


def cache_bas(P):
    r = REL(P); ch, fa, dos = tronc(r, False); x, y, a = P.T; b = np.zeros(len(P), bool)
    for o, R_ in ((MV.BOUTON, .62), (MV.INT, .64)): b |= (np.hypot(y - o[1], a - o[2]) < R_ + .04) & (x > x_fond(a) + .05)
    return b | (f_acc(P) < -.14) | (((np.abs(dos) < .05) | (np.abs(.0175 + vers_clair(P, r)) < .05)) & (np.minimum(np.abs(ch), np.abs(fa)) > .05)) | ((creux_de(P, TROUS_BAS) < .05) & (f_bas(P, 1) < -.07))


def cache_acc(P): return (f_bas(P) < -.14) | (np.abs(P[:, 0] - x_fond(P[:, 2]) - .14) < .04) | ((creux_de(P, TROUS_ACC) < .05) & (f_acc(P, 1) < -.07))


def vives(f, clair=0):
    """aretes vives d'une garniture : (surface, coupe, chanfrein), pour la limite clair / fonce, les creux et chaque evidement"""
    L = [(lambda P: f(P, 2), lambda P: .0175 - clair * vers_clair(P, REL(P)), 0), (lambda P: tronc(REL(P), clair > 0)[0], lambda P: tronc(REL(P), clair > 0)[2], 0)] if clair else []; nu = lambda P: f(P, 1)          # la seconde : arete du chant sur le cadre de la porte
    if f is f_haut: L += [(nu, lambda P: (lambda r: f_ouv(P, r, paroi(r)))(REL(P)), 0), (lambda P: paroi(REL(P)), lambda P: (lambda r: r[2] - r[12])(REL(P)), 0), (nu, lambda P: fente_air(P, paroi(REL(P))), 0), (lambda P: paroi(REL(P)), lambda P: np.where((P[:, 1] > 17.0) & (P[:, 2] > -141.5), REL(P)[2] + 2.6, 9.0), 0)]
    if f is f_bas: L += [(lambda P: f(P, 3), lambda P: -f_creux(P), CH_BAS), (lambda P: f(P, 4), lambda P: -f_poche(P), CH_BAS), (lambda P: f(P, 5), lambda P: -f_marche(P), CH_BAS)] + [(lambda P: f(P, 6), LOGE_BAS[0], 0), (lambda P: f(P, 6), f_palette, 0)]
    if f is f_acc: L += [(lambda P: f(P, 2), lambda P: (lambda r: r[10] - AV_ACC(P[:, 2]) - r[2])(REL(P)), .13), (lambda P: f(P, 5), bout_acc, .05), (lambda P: f(P, 3), lambda P: np.interp(P[:, 2], _AF, _YB) - P[:, 1], .07), (lambda P: f(P, 4), f_av, .06)]
    return L + [(nu, g, 0) for g in {f_haut: TROUS_HAUT, f_bas: TROUS_BAS, f_acc: TROUS_ACC}[f]]


def accroche(V, L, t):
    """amene sur l'arete exacte, ou sur le bord du chanfrein le plus proche, les sommets qui en sont a moins de t : le maillage de la grille y fait des dents ; rend les sommets et leur marque"""
    V = V.copy(); m = np.zeros(len(V), bool)
    for f, g, c in L:
        k = np.nonzero(np.abs(C._par_paquets(g, V)) < 1.3 * t + c)[0]; k = k[np.abs(C._par_paquets(f, V[k])) < 1.3 * t + c] if len(k) else k
        if not len(k): continue
        best, B_ = np.full(len(k), 9.0), V[k].copy()
        for f0, g0 in (((0, -c), (-c, 0)) if c else ((0, 0),)):
            Q = V[k].copy()
            for _ in range(6):
                a, b, A, B = f(Q) - f0, g(Q) - g0, C.gradient(f, Q), C.gradient(g, Q); aa, bb, ab = (A * A).sum(1), (B * B).sum(1), (A * B).sum(1); D = np.maximum(aa * bb - ab * ab, 1e-2 * aa * bb + 1e-12)
                Q -= np.clip(((a * bb - b * ab) / D)[:, None] * A + ((b * aa - a * ab) / D)[:, None] * B, -.04, .04)
            e = np.where((np.abs(f(Q) - f0) < .006) & (np.abs(g(Q) - g0) < .006), np.linalg.norm(Q - V[k], axis=1), 9.0); w = e < best; best[w] = e[w]; B_[w] = Q[w]
        ok = best < t; V[k[ok]] = B_[ok]; m[k[ok]] = True
    return V, m


def repare(me):
    """ferme et nettoie un maillage reduit (pouces) : triangles nuls, faces doubles, petits trous"""
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(6):
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-3); bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.index_update(); vu, tue = {}, set()
        for f in bm.faces:
            c = frozenset(v.index for v in f.verts)
            if c in vu: tue |= {vu.pop(c), f}
            else: vu[c] = f
        for e in bm.edges:
            if len(e.link_faces) > 2: tue.add(min(e.link_faces, key=lambda f: f.calc_area()))
        if tue: bmesh.ops.delete(bm, geom=list(tue), context="FACES")
        b = [e for e in bm.edges if len(e.link_faces) == 1]
        if b: bmesh.ops.holes_fill(bm, edges=b, sides=8)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        if not tue and not b and all(f.calc_area() > 2e-6 for f in bm.faces): break
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()


def cale(f, V, F_, L, t):
    """derniere mise au point : sommets poses sur la surface, puis sur les aretes ; annulee la ou un triangle s'ecraserait ou se retournerait"""
    def nor(V): a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; n = np.cross(b - a, c - a); s = np.linalg.norm(n, axis=1); return n / np.maximum(s, 1e-12)[:, None], s / 2
    n0, _ = nor(V); V1 = C._projette(f, V, 2, .02); V2, m = accroche(V1, L, t)
    for W_ in (V1, V):
        for _ in range(12):
            n, s = nor(V2); bad = (s < 5e-5) | ((n * n0).sum(1) < .35)
            if not bad.any(): return V2, m
            i = np.unique(F_[bad]); V2[i] = W_[i]; m[i] = False
    return V2, m


def bascule(f, V, F_, tours=10):
    """retourne les diagonales qui coupent une crete ou un creux : entre deux triangles voisins, garde celle dont le milieu est le plus pres de la surface f = 0"""
    F_ = F_.copy(); tot = 0
    for _ in range(tours):
        E = np.concatenate([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]]); O_ = np.concatenate([F_[:, 2], F_[:, 0], F_[:, 1]]); T_ = np.tile(np.arange(len(F_)), 3); k = E.min(1).astype(np.int64) * len(V) + E.max(1); i = np.argsort(k, kind="stable"); s = k[i]; j = np.nonzero(s[1:] == s[:-1])[0]; a, b = i[j], i[j + 1]          # a : premier triangle, arete dans son sens
        A, B_, C_, D_ = E[a, 0], E[a, 1], O_[a], O_[b]; exi = np.isin(np.minimum(C_, D_).astype(np.int64) * len(V) + np.maximum(C_, D_), k); g = np.nonzero(~exi & (C_ != D_) & (E[b, 0] == B_))[0]; A, B_, C_, D_, t0, t1 = A[g], B_[g], C_[g], D_[g], T_[a[g]], T_[b[g]]
        no = lambda p, q, r: np.cross(V[q] - V[p], V[r] - V[p]); n0, n1, m0, m1 = no(A, B_, C_), no(B_, A, D_), no(C_, A, D_), no(D_, B_, C_); l = lambda v: np.maximum(np.linalg.norm(v, axis=1), 1e-12); co = lambda p, q: (p * q).sum(1) / l(p) / l(q)
        e0, e1 = np.abs(f((V[A] + V[B_]) / 2)), np.abs(f((V[C_] + V[D_]) / 2)); mo = n0 / l(n0)[:, None] + n1 / l(n1)[:, None]; ha = lambda n, *p: l(n) / np.max([l(V[x] - V[y]) for x, y in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0]))], 0)
        ok = (e0 - e1 > .003) & (co(m0, mo) > .25) & (co(m1, mo) > .25) & (ha(m0, C_, A, D_) > .006) & (ha(m1, D_, B_, C_) > .006); w = np.nonzero(ok)[0]; w = w[np.argsort(-(e0 - e1)[w])]; pris, neuf, n = set(), set(), 0
        for x in w:
            c = (min(C_[x], D_[x]), max(C_[x], D_[x]))
            if t0[x] in pris or t1[x] in pris or c in neuf: continue
            pris |= {t0[x], t1[x]}; neuf.add(c); F_[t0[x]] = (C_[x], A[x], D_[x]); F_[t1[x]] = (D_[x], B_[x], C_[x]); n += 1
        tot += n
        if not n: break
    return F_, tot


def conge_paroi(P):
    """points de la paroi dans les conges serres de l'embrasure, que la reduction doit moins toucher"""
    r = REL(P); k = np.nonzero((r[2] > -2.7) & (np.abs(r[4]) < 2.2))[0]; m = np.zeros(len(P), bool); k = k[np.abs(paroi(r[:, k])) < .04] if len(k) else k
    if len(k): s = np.concatenate([LV0[((g[:, None] - CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2, k].T, 1 + len(k) // 4000)]); m[k] = ((s > 21.8) & (s < 26.4)) | (s > 62.8) | (s < 3.2)
    return m


def coule_(f, lo, hi, nom, tri, fin, cachee, L, pas=.075, part=.09, soin=None):
    """Comme C.coule, avec les aretes vives calees sur leur ligne exacte et une reduction en deux passes : d'abord les faces cachees, a qui reste la part donnee du budget, puis le tout."""
    t0 = time.time(); V, F_ = C.maille(f, lo, hi, pas); n0 = len(F_); V, m = accroche(V, L, .9 * pas); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F_.tolist()); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)

    def lit():
        me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); return V.reshape(-1, 3), F_.reshape(-1, 3)

    def passe(libre, but, soin=None):
        n = len(o.data.polygons); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(but / n, 1.0); d.use_collapse_triangulate = True
        if libre is not None: o.vertex_groups.clear(); o.vertex_groups.new(name="w").add(np.nonzero(libre)[0].tolist(), 1.0, "REPLACE"); d.vertex_group = "w"; d.vertex_group_factor = 1.0
        if soin is not None: g = o.vertex_groups.new(name="w"); g.add(np.nonzero(~soin)[0].tolist(), 1.0, "REPLACE"); g.add(np.nonzero(soin)[0].tolist(), .5, "REPLACE"); d.vertex_group = "w"; d.vertex_group_factor = .03
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); v = o.data; o.data = m2; bpy.data.meshes.remove(v); o.vertex_groups.clear()
    k = C._par_paquets(cachee, V) & ~m; h = k[F_].all(1).sum(); passe(k, n0 - h + part * tri); n1 = len(o.data.polygons); passe(None, tri, soin(lit()[0]) if soin else None); me = o.data; me.name = nom
    repare(me); V, F_ = lit(); V, m2 = cale(f, V, F_, L, .05); F_, nb = bascule(f, V, F_); V, m2 = cale(f, V, F_, L, .05); F_, nc = bascule(f, V, F_); v = bpy.data.meshes.new(nom); v.from_pydata(V.tolist(), [], F_.tolist()); a = o.data; o.data = v; bpy.data.meshes.remove(a); me = o.data; me.name = nom; k = cachee(V)
    W_ = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER; me.vertices.foreach_set("co", (V @ W_[:3, :3].T + W_[:3, 3]).ravel()); me.materials.clear(); me.materials.append(matiere(fin)); me.polygons.foreach_set("material_index", [0] * len(F_)); me.polygons.foreach_set("use_smooth", [True] * len(F_)); me.update()
    D = (C.DIRECTIONS / np.linalg.norm(C.DIRECTIONS, axis=1, keepdims=True)) @ (W_[:3, :3] / IN).T; ni = C._depliage(o, D); o["normales"] = "champ"; o.name = nom
    print("   coule %-22s %d -> %d -> %d triangles, dont %d caches, %d sommets cales sur les aretes puis %d, %d diagonales retournees, %d ilots, %.1f s" % (nom, n0, n1, len(F_), k[F_].all(1).sum(), m.sum(), m2.sum(), nb + nc, ni, time.time() - t0), flush=True); return o


def garnitures(quoi=("haut", "bas", "acc"), tri=(4470, 4560, 1580)):
    L = []; trous_()
    if "haut" in quoi: L.append(dict(p=normales_(coule_(f_haut, (15.2, 3.9, -146.6), (25.9, 28.8, -113.4), "PP_GARNITURE_HAUT", tri[0], "garniture_claire", cache_haut, vives(f_haut, 1), soin=conge_paroi), 50.0, redresse), nom="PP_GARNITURE_HAUT", os_=PP, atlas="C", densite=1.0, eclate=(-8, 0, 0), ref="[M] t980_pilote_z, n330kt_ml_pil, hls_vyb [O] figure du manuel", libelle="Garniture claire du haut de la porte, moulée autour de la glace"))
    if "bas" in quoi: L.append(dict(p=normales_(coule_(f_bas, (19.6, -11.4, -145.6), (25.9, 11.2, -113.0), "PP_GARNITURE_BAS", tri[1], "garniture_noire", cache_bas, vives(f_bas, -1)), 50.0), nom="PP_GARNITURE_BAS", os_=PP, atlas="C", densite=1.0, eclate=(-8, 0, 0), ref="[M] t980_pilote_z, n330kt_ml_pil, hls_vyb [O] figure du manuel", libelle="Garniture foncée du bas de la porte : creux du levier, poche et renfoncement où se replie le marchepied"))
    if "acc" in quoi: L.append(dict(p=normales_(coule_(f_acc, (19.4, .4, -142.2), (24.9, 7.8, -115.8), "PP_ACCOUDOIR", tri[2], "cuir_noir", cache_acc, vives(f_acc), .07, .08), 50.0), nom="PP_ACCOUDOIR", os_=PP, atlas="C", densite=1.1, eclate=(-12, 0, 0), ref="[M] hls_vyb, n330kt_ml_pil [O] figure du manuel", libelle="Accoudoir gainé de cuir, qui remonte à l'avant pour porter la bouche d'air"))
    return L
