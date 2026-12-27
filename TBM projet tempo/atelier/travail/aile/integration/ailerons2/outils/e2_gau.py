import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
from remplace import applique
A = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(A + "pieces_aile_gauchissement.py", [
 ("(aile gauche, repere H en pouces, etat de repos : gouvernes au neutre, spoiler leve de 1,5 deg).", "(aile gauche, repere H en pouces, etat de repos : gouvernes au neutre, spoiler leve de 2,4 deg)."),
 ('PEINT, INT, BLANC = "fuselage_ext", "aile_int_blanc", "peinture_blanche"\n', 'PEINT, INT, BLANC = "fuselage_ext", "aile_int_blanc", "peinture_blanche"\nNOIR, GRIS, FONTE, BRONZE = "fond_vis", "soute_gris", "fonte_sombre", "acier_sombre"      # gris tres fonce du fond des joints ; appret gris du logement du spoiler ; ferrures du spoiler ; vis gris-bronze\n'),
 ('''def _nez(x): S = G.section_aileron(x, 17, 2); return S[2:25][[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 19, 22]], float(S[1, 0]), float(S[25, 0])
''', '''JOINT, CREUX = .32, .15      # joint avant d'extrados : jour visible entre la levre et le bord avant de l'aileron, [M] DGA 1372 : .33 in (manque de lumiere integre en travers du trait, donc sans effet du flou) ; le nez est .15 in sous le dessus


def _cercles(x):
    """axe (a, y) de l'aileron ; levre d'extrados ; rayon ou l'extrados passe .036 in sous la levre ; angle du bord avant de l'extrados vu de l'axe (0 = avant, 90 = haut)"""
    O = G.axe_aileron(x)[[2, 1]]; L = float(G.AILERON_H(x)); r = math.hypot(L - O[0], float(y_haut(x, L)) - float(G.EP_LEVRE) - O[1]) - .036; return O, L, r, math.acos((L - JOINT - O[0]) / r)


def _arc(O, r, T): return O + np.asarray(r, float)[..., None] * np.stack([np.cos(T), np.sin(T)], -1)


def _nez(x):
    """nez arrondi centre sur l'axe, du pied du bord avant jusqu'a la droite tangente qui descend au bord avant bas : 17 points ; et l'abscisse du debut de l'intrados"""
    O, L, r, t = _cercles(x); S = G.section_aileron(x, 17, 2); b = S[24] - O; r1 = r - CREUX; A = _arc(O, np.full(15, r1), lin(t, math.atan2(b[1], b[0]) + math.acos(min(r1 / float(np.hypot(*b)), 1.0)), 15)); return np.concatenate([A, [(A[-1] + S[24]) / 2, S[24]]]), float(S[25, 0])
'''),
 ('''def dessus(x, a0, al, n):
    """extrados de l'aileron, de a0 a la levre al : le premier centimetre derriere la levre est arrondi, sinon son arete heurterait la levre quand l'aileron monte de 2 a 6 deg"""
    P = _peau(x, np.r_[lin(a0, al - .46, n), al - .24, al - .09, al], y_haut); O = G.axe_aileron(x)[[2, 1]]; L = float(G.AILERON_H(x)); rl = math.hypot(L - O[0], float(y_haut(x, L)) - float(G.EP_LEVRE) - O[1]) - .036
    for i in range(n - 1, n + 3):
        d = P[i] - O; k = float(np.hypot(*d))
        if k > rl: P[i] = O + d * rl / k
    return P
''', '''def dessus(x, a0, n):
    """extrados de l'aileron, de a0 a son bord avant, .32 in derriere la levre : n + 6 points. Le dernier demi-pouce s'abaisse sous le niveau de la levre, sinon il la heurterait quand l'aileron monte de 2 a 6 deg ; bord avant arrondi"""
    O, L, r, t = _cercles(x); P = _peau(x, np.r_[lin(a0, L - .80, n), L - .62, L - .47], y_haut); k = np.hypot(*(P - O).T); k = np.where((P[:, 0] > L - 1.0) & (k > r), r / k, 1.0); q = np.radians([0, 30, 60, 90]); c = .045
    return np.concatenate([O + (P - O) * k[:, None], _arc(O, r - c * (1 - np.cos(q)), t + c * (1 - np.sin(q)) / r)])


def f_joint(x):
    """fond sombre du joint avant : bande qui part de .12 in sous la levre et s'arrete contre le bord avant de l'aileron, .10 in plus bas que lui ; le nez, blanc, tourne dessous"""
    O, L, r, t = _cercles(x); h = r - CREUX + .045; T_ = lin(t - .012 / r, math.acos((L + .12 - O[0]) / h), 4); return np.concatenate([_arc(O, np.full(4, h), T_), _arc(O, np.full(2, h - .025), T_[[3, 0]])])
'''),
 ('''    N, al, ab = _nez(x); bf = float(G.a_bf(x)); return np.concatenate([dessus(x, bf, al, 7), N, _peau(x, lin(ab, bf, 7), y_bas)])
''', '''    N, ab = _nez(x); bf = float(G.a_bf(x)); return np.concatenate([dessus(x, bf, 7), N, _peau(x, lin(ab, bf, 7), y_bas)])
'''),
 ('''    N, al, ab = _nez(x); t0, t1 = th(x), tb(x); h, b = float(y_haut(x, t0)), float(y_bas(x, t1)); e = max(h - b - .30, .12)
    return np.concatenate([dessus(x, t0 + .028, al, 6), N, _peau(x, lin(ab, t1 + .06, 6), y_bas), [(t1 + .062, b + .045), (t1 + .46, b + .075), (t0 + .34, b + e + .06), (t0 + .028, h - .15)]])
''', '''    N, ab = _nez(x); t0, t1 = th(x), tb(x); h, b = float(y_haut(x, t0)), float(y_bas(x, t1)); e = max(h - b - .30, .12)
    return np.concatenate([dessus(x, t0 + JOUR_TAB / 2, 6), N, _peau(x, lin(ab, t1 + .06, 6), y_bas), [(t1 + .062, b + .045), (t1 + .46, b + .075), (t0 + .34, b + e + .06), (t0 + JOUR_TAB / 2, h - .15)]])


JOUR_TAB = .060      # jour d'extrados entre l'aileron et le compensateur, le meme a toutes les stations [M] DGA 1372 : .067 in de noir equivalent
'''),
 ('return np.concatenate([_peau(x, lin(bf, t0 - .030, 4), y_haut), [(t0 - .034, h - .16)', 'return np.concatenate([_peau(x, lin(bf, t0 - JOUR_TAB / 2, 4), y_haut), [(t0 - .034, h - .16)'),
 ('''    R = []; S = nappe_plans(f_gauche); m = S.shape[1]; il = [0] * 8 + [1] * 19 + [2] * 6 + [3] * (m - 33)
    R.append(dict(p=lisse(coulee(S, PEINT, il, fins=[PEINT] * 34 + ["joint_noir"] * (m - 34)), 32), nom="AILERON_CORPS_G",''', '''    # bord avant et bas du nez en gris tres fonce : ce sont les fonds des deux joints, dessus et dessous [M] DGA 1372, XO, OE-EKZ ; le haut du nez reste blanc, comme sur l'aileron baisse de N2PD
    nez = [NOIR] * 2 + [PEINT] * 7 + [NOIR] * 10; R = []; S = nappe_plans(f_gauche); m = S.shape[1]; il = [0] * 11 + [1] * 17 + [2] * 6 + [3] * (m - 34)
    R.append(dict(p=lisse(coulee(S, PEINT, il, fins=[PEINT] * 10 + nez + [PEINT] * 5 + ["joint_noir"] * (m - 34)), 32), nom="AILERON_CORPS_G",'''),
 ('''    S = nappe_plans(f_droite); m = S.shape[1]; il = [0] * 9 + [1] * 19 + [2] * 7 + [3] * (m - 35)
    R.append(dict(p=lisse(coulee(S, PEINT, il), 32), nom="AILERON_CORPS_D",''', '''    S = nappe_plans(f_droite); m = S.shape[1]; il = [0] * 12 + [1] * 17 + [2] * 7 + [3]
    R.append(dict(p=lisse(coulee(S, PEINT, il, fins=[PEINT] * 11 + nez + [PEINT] * 7), 32), nom="AILERON_CORPS_D",'''),
 ('''    S = nappe_plans(f_tab); R.append(dict(p=lisse(coulee(S, PEINT, [0] * 3 + [1] * 3 + [2] * 3 + [3]), 32), nom="TAB_CORPS",''', '''    R.append(dict(p=lisse(coulee(nappe_plans(f_joint), NOIR), 32), nom="AILERON_JOINT_NOIR", os_="AILERON_JOINT", libelle="Fond sombre du joint avant de l'aileron, entre la lèvre d'extrados et lui", ref="[M] DGA 1372", eclate=(0, 2, -7), atlas="X", densite=.5, niv=2))
    S = nappe_plans(f_tab); R.append(dict(p=lisse(coulee(S, PEINT, [0] * 3 + [1] * 3 + [2] * 3 + [3], fins=[PEINT] * 3 + [NOIR] * 2 + [PEINT] * 5), 32), nom="TAB_CORPS",'''),
 ('''    # charniere piano : fut a noeuds alternes autour de la broche, et sa broche qui depasse un peu aux deux bouts
    a, b = G.axe_tab(201.0), G.axe_tab(239.0); u = uni(b - a); a = a + u * ((float(x_plan("aileron_i", a[1], a[2])) + .04 - a[0]) / u[0]); b = b + u * ((float(x_plan("aileron_e", b[1], b[2])) - .04 - b[0]) / u[0]); l = float(np.linalg.norm(b - a)); n = 24; z = lin(0, l, n + 1); pr = [(0, 0)]
    for k in range(n): r = .046 if k % 2 == 0 else .038; pr += [(z[k] + .012, r), (z[k + 1] - .012, r)]
    p = revolution(pr + [(l, 0)], 8, "acier_sombre", seuil=80); q = somme([tige(z0, z1, .022, 6, "acier_usine", ch=.008) for z0, z1 in ((-.10, .05), (l - .05, l + .10))])
    R.append(dict(p=lisse((p + q).T(repere(a, u)), 50), nom="TAB_CHARNIERE",''', '''    # charniere piano : fut noir et regulier au fond du jour, .05 in sous l'extrados d'un bout a l'autre (memes stations que les deux bords, sinon le trait changeait d'epaisseur), et sa broche qui depasse un peu aux deux bouts
    S = nappe_plans(lambda x: np.array([(th(x) + .026 * math.cos(q), float(y_haut(x, th(x))) - .076 + .026 * math.sin(q)) for q in np.radians(180 - 45 * np.arange(8))])); p = coulee(S, "noir_satin")
    for i, j in ((0, 1), (-1, -2)): o = S[i].mean(0); p = p + tige(-.04, .10, .018, 6, "acier_usine", ch=.008).T(repere(o, uni(o - S[j].mean(0))))
    R.append(dict(p=lisse(p, 50), nom="TAB_CHARNIERE",'''),
 # trappe et vis
 ('''    R.append(dict(p=T.tole("AILERON_TRAPPE", PEAU, c, d0=-.01, d1=.016, biseau=.012, fin=PEINT, maille=(2.0, 3.0), dos=False), nom="AILERON_TRAPPE",''', '''    R.append(dict(p=T.moulure(PEAU, c, [(.030, .003), (-.004, .003)], NOIR, boucle=False, bord=(1.0, 1.5)), nom="AILERON_TRAPPE_JOINT", os_="AILERON", libelle="Trait sombre autour de la trappe du vérin", ref="[M] XO, N850BN", eclate=(0, -6, -12), atlas="Y", ouvert=1, niv=1, **cmt))
    R.append(dict(p=T.tole("AILERON_TRAPPE", PEAU, c, d0=-.01, d1=.018, biseau=.010, fin=PEINT, fin_chant=NOIR, maille=(2.0, 3.0), dos=False), nom="AILERON_TRAPPE",'''),
 ('''    vs = [(206.9, -164.75), (206.98, -166.95), (206.62, -169.65), (204.25, -169.95), (202.05, -169.85), (201.98, -167.1), (202.3, -164.75), (204.6, -164.72)]; v = T.vis_fraisee(.25, "vis_peinte", "croix", h=.006, n=12); R.append(dict(p=libre(T.seme(v, T.reperes(PEAU, uvb(vs), .014, sens=(.6, .8)))),''', '''    vs = [(206.9, -164.75), (206.80, -166.95), (206.60, -169.65), (204.25, -169.95), (202.05, -169.85), (202.14, -167.1), (202.3, -164.75), (204.6, -164.72)]; v = T.vis_fraisee(.30, BRONZE, "croix", h=.006, n=16); R.append(dict(p=libre(T.seme(v, T.reperes(PEAU, uvb(vs), .016, sens=(.6, .8)))),'''),
 # spoiler
 ('# ================================================================== 4. SPOILER : plaque, caisson, ferrures (groupe SPOILER, repos leve de 1,5 deg)', '# ================================================================== 4. SPOILER : plaque, caisson, ferrures (groupe SPOILER, repos leve de 2,4 deg)'),
 ('(CORDE_SP, 0), (CORDE_SP, 2), (0, 2)]] * len(X)), PEINT, [0, 0, 0, 1, 2, 1], fins=[PEINT] * 4 + [INT, PEINT])', '(CORDE_SP, 0), (CORDE_SP, 2), (0, 2)]] * len(X)), PEINT, [0, 0, 0, 1, 2, 1], fins=[PEINT] * 3 + [NOIR, INT, PEINT])      # tranche arriere gris tres fonce : au neutre elle fait le trait sombre [M] DGA 1372 ; le reste du dessous est clair, spoiler leve [M] N2PD'),
 ('''    B = lambda d: [(37, 1.2), (43.2, min(11.6, d - 1.4)), (45, d), (76.2, d), (77.8, min(11.6, d - 1.4)), (78.4, 1.2)]; d1 = 20.0 * MM''', '''    B = lambda d: [(37, 1.2), (43.2, min(11.6, d - 1.4)), (45, d), (76.2, d), (77.8, min(11.6, d - 1.4)), (78.1, 6.4), (78.4, 1.2)]; d1 = 20.0 * MM'''),
 ('p = p + coulee(bande_sp(X, [B(d) for d in D]), INT, [0, 1, 1, 1, 0, 2], dec=1600)', 'p = p + coulee(bande_sp(X, [B(d) for d in D]), INT, [0, 1, 1, 1, 0, 0, 2], fins=[INT] * 5 + [GRIS, INT], dec=1600)      # haut de la paroi arriere, vu au neutre sous la tranche : gris'),
 ('[[(74.4, 1.2), (74.4, 12.9), (76.1, 12.9), (77.7, 11.5), (78.3, 1.2)]] * 2), INT, dec=1900)', '[[(74.4, 1.2), (74.4, 12.9), (76.1, 12.9), (77.7, 11.5), (78.0, 6.4), (78.3, 1.2)]] * 2), INT, fins=[INT] * 4 + [GRIS, INT], dec=1900)'),
 ('p = p + feraille(MF, adouci(JOUE, 1.6), a, b, BLANC, .03)', 'p = p + feraille(MF, adouci(JOUE, 1.6), a, b, FONTE, .03)      # joues gris sombre [M] N2PD : trois fois plus sombres que le logement'),
 ('p = p + feraille(MA, adouci(GRIFFE, 1.6), a, b, BLANC, .02)', 'p = p + feraille(MA, adouci(GRIFFE, 1.6), a, b, FONTE, .02)      # gris sombre, pattes claires [M] N2PD'),
])
