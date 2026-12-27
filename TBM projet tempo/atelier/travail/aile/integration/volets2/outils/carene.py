# ================================================================== carenages : face exterieure des six demi-coques (mm, repere du rail)
QUILLES = dict(                                                                      # quille mobile abaissee de 7 mm au plus sous le bout des rails (tolerance des cotes : 12 mm)
    I=[(0, 262.5), (150, 261.5), (225, 265), (300, 271.5), (336, 277.3), (387, 372)], C=[(0, 210.5), (70, 208.6), (140, 207.2), (220, 215), (317, 232), (363, 316)], E=[(0, 151), (70, 148.2), (132, 146.6), (200, 150), (262, 157), (308, 236)])
QUILLES_FIXES = dict(                                                                # [M] vrai TBM 960 F-HAHF (photo EB237554, camera calee a 3,6 mm pres sur les trois carenages mobiles), nez E confirme sur N883CA ; I cache par la trappe en avant de s = -210 : nez des cotes, courbe [E] a l'image des deux autres
    I=[(-390, 352), (-374, 336), (-350, 318), (-310, 299), (-265, 283.5), (-210, 272.5), (-154, 267.5), (-78, 264), (-10, 262.5)],
    C=[(-341, 297), (-333, 286), (-317, 270.5), (-302, 259.5), (-268, 245.5), (-233, 235.5), (-197, 227.5), (-160, 220.5), (-62, 211), (-10, 210.6)],
    E=[(-311, 236), (-299, 222), (-275, 209.5), (-257, 201.5), (-237, 194), (-216, 186.5), (-178, 177.5), (-147, 171), (-112, 164), (-64, 155.5), (-10, 151.5)])
SECTION = dict(                                                                      # demi-largeurs (-1 : cote fuselage, 1 : cote bout d'aile) et profondeur, de la base a la quille
    C=[(-1, 0), (-.945, .06), (-.86, .2), (-.775, .42), (-.70, .62), (-.56, .81), (-.32, .95), (0, 1.0), (.32, .95), (.56, .81), (.70, .62), (.775, .42), (.86, .2), (.945, .06), (1, 0)],
    I=[(-1, 0), (-.95, .06), (-.885, .2), (-.82, .42), (-.75, .64), (-.65, .83), (-.47, .95), (-.14, .99), (.20, 1.0), (.52, .97), (.76, .865), (.89, .68), (.94, .45), (.957, .2), (.972, .06), (1, 0)],
    E=[(-1, 0), (-.94, .07), (-.86, .22), (-.76, .42), (-.62, .60), (-.38, .77), (-.02, .90), (.34, .985), (.58, 1.0), (.80, .955), (.93, .84), (.985, .66), (1.0, .42), (1.0, .2), (1.0, 0)])
FLANC_E = 7.5                                                                        # [M] F-HAHF : bord haut du flanc exterieur du carenage mobile E, sous la peau du volet (mm) ; la plaque de bout du volet le recouvre et descend plus bas (VOLET._lame)
JOINT = dict(fixe=-10.0, mobile=0.0)                                                 # joint droit de 10 mm entre les deux moities
N_SECTION = 28                                                                       # segments d'une section, moitie de chaque cote de la quille
# poupe fermee : les deux flancs convergent jusqu'a une arete arrondie (rayon 5 a 6,5 mm) dans le plan t = ARETE [M] N2PD vu de l'arriere (photo de fevrier 2022), N961PG et XO125 vus d'en bas ; pli adouci a 45 mm de l'arete
ARETE = dict(I=12.0, C=-2.0, E=-22.0); R_ARETE = dict(I=6.0, C=5.0, E=6.5)
LARGEURS = dict(                                                                     # (distance d en avant du bord arriere, demi-largeur depuis l'arete) : cote fuselage, cote bout d'aile. [M] a +-6 mm : largeurs au droit des vis sur N2PD, convergence de N961PG. I cote fuselage : plus plein, le bout du rail passe la
    C=([(45, 14.3), (55, 16.2), (75, 18.7), (155, 27.7), (240, 35.7), (320, 40.7), (356, 42.0)], [(45, 17.7), (55, 20.0), (75, 23.1), (155, 34.3), (240, 44.2), (320, 50.4), (356, 52.0)]),
    I=([(30, 29.0), (45, 33.0), (85, 37.0), (200, 42.0), (320, 44.0)], [(45, 15.0), (55, 17.0), (75, 19.6), (155, 29.0), (240, 37.4), (320, 42.7), (380, 44.0)]),
    E=([(45, 18.0), (55, 20.0), (75, 22.5), (155, 29.5), (240, 35.5), (293, 38.0)], [(45, 28.0), (62, 37.0), (90, 44.0), (320, 44.0)]))
POUPE_V = dict(I=([0, .45, .7, .92, 1], [1, .66, .5, .3, 0]))                        # [M] N2PD : la facette claire de la poupe interieure est large de 14 mm en haut et s'efface vers le bas ; section en V du cote du bout d'aile, moins marquee ici
D_MOBILE = dict(I=(0, .6, 2.2, 4.4, 14, 28, 40, 50, 65, 85, 115, 160, 220), C=(0, .5, 1.9, 3.8, 14, None, 40, 50, 65, 85, 115, 160, 220), E=(0, .6, 2.4, 4.8, 13, None, 38, 48, 58, 70, 92, 112, 160)); D_DROIT = 110.0
PHI_FIXE = (0, 2.2, 4.7, 7.5, 11, 15.6, 22.4, 31.6, 45, 64, 90)                      # stations de la moitie fixe : u = 1 - cos(phi), resserrees vers le nez


def _lin(P, s):
    """ligne douce par les points (s, h) : interpolation cubique monotone par morceaux"""
    P = np.array(P, float); x, y = P[:, 0], P[:, 1]; d = np.diff(y) / np.diff(x); m = np.r_[d[0], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0), d[-1]]; s = np.asarray(s, float); i = np.clip(np.searchsorted(x, s) - 1, 0, len(x) - 2); l = x[i + 1] - x[i]; u = (s - x[i]) / l
    return (1 + 2 * u) * (1 - u) ** 2 * y[i] + u * (1 - u) ** 2 * l * m[i] + u * u * (3 - 2 * u) * y[i + 1] + u * u * (u - 1) * l * m[i + 1]


def _plans(k):
    o = np.array(G.RAILS[k].pt(0, 0, 0)); return o, *[np.array(G.RAILS[k].pt(*e)) - o for e in np.eye(3)]


def h_peau(k, s, t, face="b"):
    """hauteur h (mm) de la peau exterieure au point (s, t) du repere du rail"""
    o, es, eh, et = _plans(k); s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); h = np.full(s.shape, 300.0); f = G.y_haut if face == "h" else G.y_bas
    for _ in range(14): P = o + s[..., None] * es + h[..., None] * eh + t[..., None] * et; h = h + (np.asarray(f(P[..., 0].ravel(), P[..., 2].ravel())).reshape(s.shape) - P[..., 1]) / G.H_VOLET[1] * 25.4
    return h


def s_bf(k):
    """abscisse s du bord de fuite du volet dans le plan du rail"""
    s, x = 300.0, G.RAILS[k].x
    for _ in range(12): q = G.RAILS[k].pt(s, float(h_peau(k, s, 0.0)), 0); s += (float(q[2]) - float(G.a_bf(float(q[0])))) * 25.4
    return s


def _s_levre(k):
    """abscisse s de la levre d'intrados de l'aile dans le plan du rail"""
    s = -110.0
    for _ in range(8): s += (float(G.RAILS[k].pt(s, 300, 0)[2]) - float(G.LEVRE_B(np.array([G.RAILS[k].x]))[0])) * 25.4
    return s


def _section(k):
    """section lissee, coupee en N_SECTION segments a pas de rotation presque egal : (a, b) du bord fuselage a la quille (b = 1) puis au bord bout d'aile"""
    D = G.CARENAGES[k]; w, p = (D["t"][1] - D["t"][0]) / 2, D["prof"]; Q = np.array(SECTION[k]) * (w, p); E = np.r_[2 * Q[:1] - Q[1:2], Q, 2 * Q[-1:] - Q[-2:-1]]; L = []; u = np.linspace(0, 1, 40, endpoint=False)[:, None]
    for i in range(1, len(E) - 2):      # Catmull-Rom centripete
        a, b, c, d = E[i - 1:i + 3]; t0 = 0.0; t1 = t0 + math.dist(a, b) ** .5; t2 = t1 + math.dist(b, c) ** .5; t3 = t2 + math.dist(c, d) ** .5; t = t1 + (t2 - t1) * u; A1, A2, A3 = (t1 - t) / t1 * a + t / t1 * b, (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c, (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
        B1, B2 = (t2 - t) / t2 * A1 + t / t2 * A2, (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3; L.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    X = np.concatenate(L + [Q[-1:]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; n = 900; g = np.linspace(0, l[-1], n + 1); X = np.stack([np.interp(g, l, X[:, i]) for i in (0, 1)], 1); r = int(9.0 / (l[-1] / n)); z = np.arange(-r, r + 1) / r; z = (1 - z * z) ** 2; z /= z.sum()
    X = np.stack([np.convolve(np.r_[2 * X[0, i] - X[r:0:-1, i], X[:, i], 2 * X[-1, i] - X[-2:-r - 2:-1, i]], z, "valid") for i in (0, 1)], 1); X[:, 1] *= p / X[:, 1].max(); X[0], X[-1] = Q[0], Q[-1]; j = int(np.argmax(X[:, 1])); R = []      # lissage sur 9 mm : aucun meplat entre les points releves
    for A, m in ((X[:j + 1], N_SECTION // 2), (X[j:], N_SECTION - N_SECTION // 2)):
        d = np.diff(A, axis=0); l = np.linalg.norm(d, axis=1); f = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); c = np.r_[0, np.cumsum(.72 * np.abs(np.gradient(f)) / np.abs(np.gradient(f)).sum() + .28 * l / l.sum())]; g = np.linspace(0, c[-1], m + 1); R.append(np.stack([np.interp(g, c, A[:, i]) for i in (0, 1)], 1))
    return np.concatenate([R[0], R[1][1:]]) / (w, p)


SECTIONS = {k: _section(k) for k in "ICE"}


def demi_largeur(k, cote, d):
    """distance (mm) entre l'arete de la poupe et le flanc (cote 0 : fuselage, 1 : bout d'aile), a la distance d en avant du bord arriere : quart de rond, droite tangente, puis la courbe relevee"""
    T = LARGEURS[k][cote]; d = np.asarray(d, float); r = R_ARETE[k]; x, y = T[0][0] - r, T[0][1]; f = math.atan2(y, x) + math.acos(r / math.hypot(x, y)); xt, yt = r + r * math.cos(f), r * math.sin(f)
    return np.where(d < xt, np.sqrt(np.clip(r * r - (r - d) ** 2, 0, None)), np.where(d < T[0][0], yt + (d - xt) * (y - yt) / (T[0][0] - xt), _lin(T, np.minimum(d, T[-1][0]))))


def _bord_arriere(k):
    """bord arriere de la moitie mobile dans le plan du rail : s en fonction de la profondeur b (0 base, 1 quille) ; droit et oblique, coin haut et coin bas arrondis"""
    Q = QUILLES[k]; (se, he), (sh_, hh) = Q[-2], Q[-1]; b = np.linspace(0, 1, 401); s = se + (1 - b) * (sh_ - se) - (15 * np.clip(1 - b / .22, 0, 1) ** 2 if k == "E" else 7 * np.clip(1 - b / .09, 0, 1) ** 2)      # [M] F-HAHF : coin haut vif en C, rayon 11 mm en E
    u, v = np.array([sh_ - se, hh - he]) / math.dist((se, he), (sh_, hh)), np.array([Q[-3][0] - se, Q[-3][1] - he]) / math.dist(Q[-3], (se, he)); q = math.acos(float(u @ v)) / 2; r = 9.0; l = r / math.tan(q); o = np.array([se, he]) + (u + v) / np.linalg.norm(u + v) * r / math.sin(q); a0, a1 = (math.atan2(*(np.array([se, he]) + e * l - o)[::-1]) for e in (u, v)); a1 = a0 + (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; A = o + r * np.stack([np.cos(np.linspace(a0, a1, 60)), np.sin(np.linspace(a0, a1, 60))], 1)      # [M] coin bas : rayon 8 a 10 mm
    P = (hh - he) * (1 - b); y = A[:, 1] - A[-1, 1]; z = P < y[0]; s[z] = np.interp(P[z], y[::-1], A[::-1, 0]); return b, s


def stations(k):
    """distances d (mm) en avant du bord arriere, de l'arete au joint ; la station None est celle ou le bord de fuite du volet passe, a 4 mm pres"""
    b, s = _bord_arriere(k); d0 = float(s[0]) - s_bf(k) + 4; return np.array([d0 if d is None else d for d in D_MOBILE[k]]), d0


def coque(k, moitie):
    """points (stations du nez vers l'arriere, section, 3) de la face exterieure, en mm dans le repere du rail ; j = 0 : base cote fuselage"""
    D = G.CARENAGES[k]; t0, t1 = D["t"]; S = SECTIONS[k]; a, b = S.T; tm, w = (t0 + t1) / 2, (t1 - t0) / 2; m = len(a); jq = N_SECTION // 2
    if moitie == "fixe":
        Q = QUILLES_FIXES[k]; s0, s1 = Q[0][0], JOINT["fixe"] + dict(I=1.0, C=1.0, E=3.0)[k]; u = 1 - np.cos(np.radians(PHI_FIXE)); s = np.repeat((s0 + (s1 - s0) * u)[:, None], m, 1); f = np.sqrt(np.clip(1 - (1 - u) ** (2.6 if k == "C" else 2), 0, 1)); bout = dict(I=20.0, C=3.0, E=8.0)[k]; g = f * dict(I=1.3, C=1.0, E=1.7)[k]; g = g / (1 + g ** 9) ** (1 / 9) if k != "C" else g; g = g / g[-1]      # plan : [M] vraie piece du carenage central et XO125, plus plein qu'une ellipse
        tl, tr = bout + (t0 - bout) * (np.minimum(1, 1.07 * f) if k == "E" else f), bout + (t1 - bout) * g; t = tl[:, None] + (tr - tl)[:, None] * (a[None] + 1) / 2
        q = _lin([(s0, 0.0)] + [(x, float(h_peau(k, x, tm)) - y) for x, y in Q[1:]] + [(s1 + 1, float(h_peau(k, s1, tm)) - Q[-1][1])], s[:, 0])[:, None]
        hb = h_peau(k, s, t); lv = _s_levre(k); h = hb - (.8 if k == "E" else .4) - 1.9 * np.clip((s - lv) / 30, 0, 1) * (1 - b[None]) - b[None] * q      # derriere la levre de l'aile, 2,3 mm de jeu sous le nez du volet, qui glisse la
        return np.stack([s, h, t], -1)
    Q = QUILLES[k]; (se, he), (sh_, hh) = Q[-2], Q[-1]; dd, d0 = stations(k); B, F = _bord_arriere(k); bs = (b[:jq + 1] + b[::-1][:jq + 1]) / 2; bs = np.r_[bs, bs[::-1][1:]]; L = []; te = s_bf(k)
    for d in np.r_[dd, 1e9]:
        z = np.clip(1 - d / 100, 0, 1) ** 2; bb = b * (1 - z) + bs * z; aa = np.r_[np.interp(bb[:jq], b[:jq + 1], a[:jq + 1]), a[jq], np.interp(-bb[jq + 1:], -b[jq:], a[jq:])]; fin = np.interp(bb, B, F); v = 0 if d <= D_DROIT else (d - D_DROIT) / (float(F[0]) - D_DROIT)
        s = fin - d if d <= D_DROIT else (fin - D_DROIT) * max(0.0, 1 - v); dl = fin - s if d < 1e8 else 0 * s + 1e3; tl, tr = ARETE[k] - demi_largeur(k, 0, np.minimum(dl, 999)), ARETE[k] + demi_largeur(k, 1, np.minimum(dl, 999)); t = (tl + tr) / 2 + aa * (tr - tl) / 2
        if k == "E": t = np.where(aa >= .98, tr, np.minimum(t, tr))
        if k in POUPE_V: z = np.clip(1 - dl / 60, 0, 1); v = (aa - a[jq]) / (1 - a[jq]); v = np.where(np.arange(m) > jq, v * (1 - z) + np.interp(bb, *POUPE_V[k]) * z, v); t = (tl + tr) / 2 + (a[jq] + (1 - a[jq]) * v) * (tr - tl) / 2
        hb = h_peau(k, np.minimum(s, te - 4), t); g = np.clip((s - te + 4) / (sh_ - te + 4), 0, 1); hb = hb * (1 - g) + hh * g; kq = _lin(list(Q[:-1]) + [(sh_, he + (he - Q[-3][1]) / (se - Q[-3][0]) * (sh_ - se))], s)
        if k == "E": hb = hb - np.where(np.arange(m) > jq, FLANC_E * np.clip((dl - 92) / 20, 0, 1), 0)
        h = hb - .4 - bb * (hb - kq)
        if k == "I": h -= 1.5 * np.clip((s - 300) / 35, 0, 1) * (1 - bb) ** 8      # pres du bord de fuite la levre touchait la peau du volet
        L.append(np.stack([s, h, t], -1))
    return np.array(L[::-1])


def flanc(k, cote, s):
    """t (mm) du bord haut de la moitie mobile, cote fuselage (0) ou bout d'aile (1), a l'abscisse s : la peau d'intrados du volet s'arrete au-dessus de cette ligne"""
    P = coque(k, "mobile")[:, 0 if cote == 0 else -1]; return np.interp(s, P[:, 0], P[:, 2])
