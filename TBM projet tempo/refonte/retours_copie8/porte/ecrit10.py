# ecrit10.py (28/12, une seule fois) : bande arriere, jonc, niche beige, joue haute, ilot au trace de l'utilisateur
f="refonte/porte6/src/pieces6_porte8.py"; t=open(f,encoding="utf-8",newline="").read(); nl="\r\n" if "\r\n" in t else "\n"; t=t.replace("\r\n","\n"); L=t.split("\n")
def lig(debut,neuf):
    k=[i for i,x in enumerate(L) if x.startswith(debut)]; assert len(k)==1,(debut,len(k)); L[k[0]]=neuf
def bloc(nom,neuf):
    i=[k for k,x in enumerate(L) if x.startswith("def %s("%nom)]; assert len(i)==1,nom; i=i[0]; j=i+1
    while j<len(L) and (L[j].startswith((" ","\t")) or not L[j].strip()): j+=1
    while not L[j-1].strip(): j-=1
    L[i:j]=neuf.strip("\n").split("\n")
lig("YB = ","YB = [(-142.6, 1.25), (-140.0, 1.36), (-138.7, 1.55), (-137.2, 1.82), (-135.5, 2.08), (-133.9, 2.33), (-132.4, 2.55), (-131.2, 2.68), (-130.3, 2.68), (-129.4, 2.56), (-128.6, 2.30), (-127.7, 1.86), (-126.9, 1.46), (-126.1, 1.14), (-125.2, .98), (-124.2, .95), (-122.1, 1.05), (-119.9, 1.30), (-118, 1.5), (-116.0, 1.65)]          # bord bas de la joue : moyenne de F-HAHF et p14 (porte/releve_fh.py, 28/12), qui s'accordent a 2 mm")
lig("EA = ","EA = [(-142.6, 7), (-139.8, 8), (-138.6, 12), (-137, 18), (-135, 24.5), (-133, 28.5), (-130, 31), (-120.4, 31), (-119.2, 30), (-118.2, 26), (-117.4, 17), (-116.8, 5), (-116.2, -9), (-115.4, -20)]          # saillie de l'arete devant S (mm) ; a l'arriere l'accoudoir s'arrete net contre la bande plate")
lig("POCHE = ","POCHE = [(-139.52, 1.78), (-139.36, 1.20), (-138.95, .30), (-138.30, -.85), (-137.55, -1.75), (-136.75, -2.40), (-135.8, -2.84), (-134.75, -3.04), (-133.75, -2.92), (-133.05, -2.52), (-132.55, -1.90), (-132.12, -1.26), (-131.6, -.82), (-130.95, -.62), (-130.2, -.55), (-128.4, -.45), (-126.7, -.34), (-126.05, -.10), (-125.85, .40), (-125.90, 1.00), (-126.35, 1.46), (-127.3, 2.00), (-128.2, 2.58), (-129.2, 3.04), (-130.5, 3.24), (-132.5, 3.06), (-135.0, 2.70), (-137.5, 2.26), (-139.0, 2.00)]          # ouverture (a, y), relevee au ras du panneau : p14 et F-HAHF")
lig("CAVE = ","CAVE = [(-139.78, 2.3), (-139.55, 1.1), (-139.1, .1), (-138.5, -1.1), (-137.7, -2.2), (-136.5, -3.15), (-134.6, -3.65), (-131.5, -3.6), (-128.4, -3.4), (-126.3, -2.7), (-125.55, -1.3), (-125.5, .4), (-125.6, 1.4), (-126.5, 2.3), (-128.4, 3.4), (-131, 3.7), (-135.5, 3.1), (-138.6, 2.6)]          # la cavite, plus grande que l'ouverture devant et dessous")
lig("LEVRE = ","LEVRE = 7.0                                                                           # rayon de la levre du vide-poche : bord moule a grand rayon (F-HAHF)")
lig("BORD_S = ","BORD_S = [(-124.50, 4.20), (-123.9, 4.10), (-123.2, 4.05), (-122.4, 4.07), (-121.6, 4.18), (-121.0, 4.40), (-120.66, 4.72), (-120.40, 5.15)]          # bord de l'ilot contre le panneau (a, y), releve sur p14 le long du trace rouge de l'utilisateur")
lig("TIR = ","TIR = dict(L=2.42, H=.84, k=1.25, a=-121.62, x=22.13)                                    # platine de la tirette")
lig("FENTE_A = ","A0 = -139.90                                                                          # bout arriere de l'accoudoir, avant le cisaillement qui le met parallele a la bande\nBANDE = [(-.6, -138.9), (.4, -139.2), (1.4, -139.5), (2.3, -139.8), (3.4, -140.35), (4.6, -140.85), (6.5, -141.45), (8.0, -141.85), (9.4, -142.2), (11.6, -142.95)]          # (y, a) : bord interieur de la bande plate arriere, F-HAHF et p14 a 2 mm pres\nJONC = [(-145.5, 2.05), (-141.0, 2.05), (-139.85, 2.07), (-139.2, 2.33), (-137.5, 2.68), (-135.0, 3.12), (-132.5, 3.50), (-130.5, 3.66), (-129.0, 3.46), (-127.9, 2.92), (-127.0, 2.34), (-126.0, 1.84), (-125.0, 1.66), (-121.0, 1.62), (-118.5, 1.64), (-113.5, 1.66)]          # (a, y) : joint entre panneau du creux et panneau du bas ; visible seulement sur la bande arriere et au bord avant, comme sur les photos\nNICHE_E, NICHE_B = 15.0, 5.0                                                          # renfoncement de l'echelle, MEME matiere : profondeur en haut (chapes a -11 mm), en bas")
i=[k for k,x in enumerate(L) if x.startswith("def _courbe(")][0]
L[i:i]=["def a_bande(y): return _pch(np.asarray(y, float), BANDE)","def y_jonc(a): return _pch(np.asarray(a, float), JONC)","def _rampe(x, a, b, r=.22):","    \"\"\"pente droite de 0 a 1 entre a et b, coins ronds : un epaulement moule, sans le milieu raide de _s\"\"\"","    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); h = 1 / (1 - r); return np.where(t < r, h * t * t / (2 * r), np.where(t > 1 - r, 1 - h * (1 - t) ** 2 / (2 * r), h * (t - r / 2)))"]
bloc("contour_ilot",'''
def contour_ilot():
    """bord de l'ilot dans son plan moyen, de la fin de l'arete droite (A_B) au pied du S, en passant par-dessus la bouche : trace rouge de l'utilisateur sur la photo du vrai 960 (audit, point 5), releve par porte/releve_ilot.py"""
    def f():
        A = np.array([A_B, A_B + .25]); D = sur_dessus(_xe(A) + R1, A); av = np.array([(-1.15, -1.88), (-.30, -1.86), (.42, -1.66), (.86, -1.24)]); arc = np.array([(r * math.cos(w), r * math.sin(w)) for w, r in zip(np.radians([-28, -6, 16, 38, 60, 84, 108, 130]), [1.26, 1.22, 1.20, 1.24, 1.32, 1.40, 1.44, 1.45])]); S_ = np.array([[_pch(a, PP.XF) - PLAGE, y, a] for a, y in BORD_S[::-1]])
        e = sur_dessus(np.array([_pch(A_J + .02, PP.XF) + .05]), np.array([A_J + .02])); return _lisse(np.concatenate([uv_(D), av, arc, uv_(S_), uv_(e)]))
    return memo("ci", f)
''')
bloc("relief",'''
def relief(q):
    """hauteur (mm) du panneau devant S : le creux du levier au-dessus du jonc (bord franc contre la bande arriere, epaulement en pente sous la ceinture), le renfoncement de l'echelle au-dessous"""
    q = K._q(q); P = K.point(q); y, a = P[:, 1], P[:, 2]; d = -K.C("porte_pilote").proche(q)[1]; dc = (K._y_ceinture(a) - y) * IN; xf = _pch(a, PP.XF); yl = y_dessus(xf, a); j = y_jonc(a); av = np.where(a > -127, _s(d, 10, 46), 1.0); dans = a > a_bande(y) - .02
    b = PP.e_x(q, xf, 1) * _rampe(dc, 2.0, np.interp(a, [-138, -121], [52, 34])) * av * _s(y, j + .06, _pch(a, YT) - .30); t = np.clip((y - yl) / .46, 0, 1); b = b + av * _s(y, j, j + .55) * 7.0 * _s(-b, 3, 14) * (1 - t) ** 2 * _s(-a, 122.5, 124.2)
    n = -(NICHE_B + (NICHE_E - NICHE_B) * _s(y, -4.2, -3.0)) * _s(a, -125.32, -124.78) * _s(d, 16, 32); return np.where(y > j, b * dans, n)
''')
i=[k for k,x in enumerate(L) if x.startswith("def garniture_bas(")][0]
bloc("garniture_bas",'''
def bande_c(): return memo("bc", lambda: K.ligne(np.array([K.flanc(np.array([y]), a_bande(np.array([y])), 1)[0] for y in np.linspace(-.4, 11.5, 40)]), .06))
def jonc_c(): return memo("jc", lambda: K.ligne(np.array([K.flanc(y_jonc(np.array([a])), np.array([a]), 1)[0] for a in np.linspace(-145.4, -113.6, 120)]), .10))


def garniture_bas():
    """trois morceaux, comme sur le vrai 960 : la bande plate arriere au ras de la peau, le panneau du creux, le panneau du bas avec le vide-poche et le renfoncement de l'echelle (meme matiere partout)"""
    R = K.C("porte_pilote").decale(-(K.JEU_PORTE - 1.5) / 2); q_ = PP._vers_q; B_, J = bande_c(), jonc_c(); C = PP.COINS; po = ouverture(); V = PP.places_voyants()[3:]; vo = [PP.cercle_S(q, r) for q, r in V]; yj = lambda q: K.point(q)[1] > y_jonc(K.point(q)[2]) if np.ndim(q) == 1 else None
    haut = K.contour(["ceinture_g", (R, q_(5, -115.75)), J, B_], q_(6.5, -130), 1.5, [C, C, C, C]); bas = K.contour([(R, q_(-8.5, -124)), J], q_(-3.4, -130), 1.5, [C, C]); bande = K.contour([(R, q_(6, -143.7)), "ceinture_g", B_, J], q_(5, -142), 1.5, [C, C, 2.6, 2.6])
    vh = [i for i, (q, _) in enumerate(V) if K.point(np.atleast_2d(q))[0, 1] > y_jonc(K.point(np.atleast_2d(q))[0, 2])]; vb = [i for i in range(len(V)) if i not in vh]; k = dict(relief=relief, cache=cache, tol_mm=.4, tol_deg=10.0, fin=fin)
    m = PP.panneau_(haut, [vo[i] for i in vh], bord_mm=1.0, pas_mm=16, pas_trous=[5] * len(vh) or None, maille_mm=(11., 30.), grille=PP.grille_bas(1), **k) + PP.panneau_(bas, [po] + [vo[i] for i in vb], bord_mm=1.2, pas_mm=20, pas_trous=[8] + [5] * len(vb), maille_mm=(16., 16.), **k)
    return (m + PP.panneau_(bande, [], bord_mm=1.2, pas_mm=16, maille_mm=(40., 40.)) + mur_bande()).etiquette(BAS) + vide_poche() + PP.voyants(V, relief)[0]


def mur_bande():
    """flanc droit de la bande, de son chant au fond du creux"""
    c = bande_c(); l = c.stations(8.0, 1.0, .2); P = K.point(c.a(l)); g = (P[:, 1] > 2.12) & (P[:, 1] < K._y_ceinture(P[:, 2]) - .10); l = l[g]; q = c.a(l); s = 1.0 if K.point(q + c.normale(l) * .05)[len(l) // 2, 2] < P[g][len(l) // 2, 2] else -1.0; b = np.minimum(relief(q - s * c.normale(l) * (1.4 / IN)), -.5); Q = q + s * c.normale(l) * (.74 / IN)
    return PP.nappe(np.stack([K.point(Q, np.full(len(l), -.9)), K.point(Q, .5 * b - 2.0), K.point(Q, b - 3.0)]), BAS, np.array([0, 0, 1.0]))
''')
bloc("section",'''
def section(A):
    """joue de l'accoudoir aux stations A : rouleau (NR rangs), filet (4), joue (3), bord bas (3), dessous (2) ; (20, n, 3)"""
    r1 = np.full(len(A), R1); xe = _xe(A); yb = _pch(A, YB); xs = K.point(K.flanc(_pch(A, YT) - .4, A, 1))[:, 0]; fi = xe + r1; y0 = _pch(A, YT) + _pch(A, TX) * (r1 - R1); yc, xc = y0 - r1, xe + r1; p = np.arctan(_pch(A, TX)); R = []; g = np.full(len(A), .62)
    for w in W_: t = np.radians(w) + p * _s(w, 40, 90); R.append(np.stack([xc - r1 * np.cos(t), yc + r1 * np.sin(t), A], 1))
    e = np.radians(-20); xg, yg = xc - r1 * math.cos(e), yc + r1 * math.sin(e); xj = xe + r1 * .10 + .022 * g
    R += [np.stack([xg + .034 * g + .002, yg - .018, A], 1), np.stack([xg + .038 * g + .004, yg - .038, A], 1), np.stack([xj + .010 * g, yg - .060, A], 1), np.stack([xj, yg - .085, A], 1)]; h = np.maximum((yg - .085) - (yb + R2), .02); xk = xj + .06 * np.clip(h, 0, 2) / 2
    for f in (.3, .65, 1): R.append(np.stack([xj + (xk - xj) * f - .010 * math.sin(math.pi * f), yg - .085 - h * f, A], 1))
    for w in np.radians([30, 60, 90]): R.append(np.stack([xk + R2 - R2 * np.cos(w), yg - .085 - h - R2 * np.sin(w), A], 1))
    yy = yg - .085 - h - R2; xd = np.maximum(xs + .30 + .48 * _s(A, -126.4, -125.5), xk + R2 + .1); return np.stack(R + [np.stack([(xk + R2 + xd) / 2, yy + .01, A], 1), np.stack([xd, yy + .02, A], 1)])
''')
i=[k for k,x in enumerate(L) if x.startswith("def retour(")][0]; j=[k for k,x in enumerate(L) if x.startswith("def accoudoir(")][0]
L[i:j]='''def cisaille(P, A):
    """le bout arriere devient parallele a la bande plate, a 1,4 mm d'elle ; l'effet s'eteint en 115 mm"""
    P = P.copy(); P[..., 2] += (a_bande(P[..., 1]) + .055 - A0) * (1 - _s(A, A0, A0 + 4.5)); return P


'''.split("\n")
t="\n".join(L)
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,b)
i=t.index("    f0 = FENTE_A; spe"); j=t.index("    # ilot : bord = joint avec le dessus")
t=t[:i]+'''    spe = np.array([A_J, A_B]); A = np.unique(np.r_[np.linspace(A0, A_B, 56), spe]); k = np.isin(A, np.r_[spe, A0]); A = A[k | (np.abs(A[:, None] - spe).min(1) > .11)]; nA = len(A)
    P1 = section(A); P2, N2, U2 = _tourne(); g = A <= A_J + 1e-6; Ad = A[g]; nd = len(Ad); fi = P1[0, g, 0]; xw = np.minimum(pied(Ad)[:, 0] + .22, _pch(Ad, PP.XF) + .3); D = cisaille(np.stack([sur_dessus(xw + (fi - xw) * f, Ad) for f in (0, .17, .34, .51, .68, .85)] + [P1[0, g]]), Ad); P1 = cisaille(P1, A); B = np.concatenate([P1, P2[:, 1:]], 1)
    m = PP.nappe(B, BAS, np.array([-.8, .6, 0.])); d = PP.nappe(D, BAS, np.array([0, 1.0, 0])); k = B.shape[1]; N0 = d.N.reshape(7, nd, 3)[-1] + m.N.reshape(len(B), k, 3)[0, :nd]; N0 = _n(N0); d.N[6 * nd:] = N0; m.N[:nd] = N0; ne = _n(np.stack([-_pch(A[nd:], TX), np.ones(nA - nd), -np.gradient(_pch(A, YT), A)[nd:]], 1)); m.N[nd:nA] = ne; m.N[nA:k] = N2[1:]
    bo = np.concatenate([D[:-1, 0], B[:, 0]]); ce = np.array([_xe(np.array([A0]))[0] + .42, 2.95, 0]); ce[2] = float(a_bande(2.95)) + .055; mb = PP.nappe(np.stack([bo, ce + (bo - ce) * .5, ce + (bo - ce) * .02]), NOIR, np.array([0, 0, -1.0]))          # bout ferme : dans le jour, on ne voit que du noir
'''+t[j:]
r("return K.detend(m + d + i + fb), B, np.r_[A, np.full(k - nA, A_B)]","return K.detend(m + d + i + fb + mb), B, np.r_[A, np.full(k - nA, A_B)]")
r("R += [F - nS * z_ / IN for z_ in (1.2, 2.4, 3.6, 5.0, 6.5)]","ef = np.ravel(K.vers_carte(F)[1]); Zm = np.maximum(6.5, np.where(F[:, 1] < y_jonc(F[:, 2]) + .1, ef + NICHE_E + 4, 0)); R += [F - nS * (Zm * z_)[:, None] / IN for z_ in (.18, .37, .55, .77, 1.0)]")
i=t.index("def repere_tirette():"); j=t.index("\n\n\n",i)
t=t[:i]+'''def repere_tirette():
    """plan de la platine : moyenne de la surface reelle de l'ilot sous son contour, releve pour qu'aucun coin ne s'enfonce"""
    def f():
        a, x = TIR["a"], TIR["x"]; h = .05; p = lambda x, a: np.array([x, float(y_dessus(np.array([x]), np.array([a]))[0]), a]); X = p(x + .106 * h, a + h) - p(x - .106 * h, a - h); D = p(x + h, a) - p(x - h, a); Z = _n(np.cross(X, D)); Z = Z * np.sign(Z[1]); X = _n(X); o = p(x, a); g = np.linspace(-.5, .5, 7); U, V = [v.ravel() for v in np.meshgrid(g * TIR["L"], g * TIR["H"])]; U = U - TIR["k"] * V
        for _ in range(4): Y = np.cross(Z, X); S = surface(uv_(o + U[:, None] * X + V[:, None] * Y))[0]; c = S.mean(0); w = np.linalg.svd(S - c)[2][2]; Z = w * np.sign(w[1]); X = _n(X - (X @ Z) * Z); o = o + ((c - o) @ Z) * Z
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, np.cross(Z, X), Z, o + (.012 + max(0.0, float(((S - o) @ Z).max()))) * Z; return M
    return memo("rt", f)
'''.rstrip("\n")+t[j:]
compile(t,f,"exec"); open(f,"w",encoding="utf-8",newline="").write(t.replace("\n",nl)); print("porte8 ecrit")
