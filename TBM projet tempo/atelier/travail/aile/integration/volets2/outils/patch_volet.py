import sys
f=sys.argv[1]+"/pieces_aile_volet.py"; s=open(f,encoding="utf8").read()
def rem(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
# --- constantes de la peau d'intrados des langues
rem('PEINT = "fuselage_ext"\n', '''PEINT = "fuselage_ext"
FE_I, FE_E, RF = 285.0, 172.0, 14.0                                                  # intrados des langues : la fente du rail se ferme a ces abscisses (le bout du rail passe 4 a 6 mm devant, sur toute la course), conges de 14 mm ; derriere, la peau est pleine jusqu'au bord de fuite. [M] presence : N2PD, XO125 et N961PG, aucun vide entre la poupe des carenages et le volet
S_TIP = 19.0                                                                         # pointe avant de la bande d'intrados de la langue interieure, entre la plaque de bout et le flanc du carenage


def bord_i(s):
    """T du bord d'intrados de la langue interieure, cote rail : cache par le haut du carenage mobile, 2,2 mm en dedans de son flanc"""
    return T0["I"] + _MV.flanc("I", 0, s) + 2.2
''')
# --- contour : langue interieure
rem('''    w0, w1 = dl(-r + Rc, NI + r), SU.w_l(SU.total(NI + r) - rt, NI + r); Rc = 8 + r
    for w in entre(w0, w1): pose(w, NI + r, 0, -r)
    pose(w1, NI + r, rt, -r, "bas", 1.0)
    for t in milieu: pose(SU.w_l(SU.total(t) - rt, t), t, rt, 0, "bas", rt)
''', '''    w0, w1 = dl(-r + Rc, NI + r), SU.w_sb(FE_I - RF, NI + r); Rc = 8 + r; dos = lambda s, t, vs, vt: pose(SU.w_sb(s, t), t, r * vs, r * vt); ligne = lambda t: SU.w_l(SU.total(t) - rt, t)
    for w in entre(w0, w1): pose(w, NI + r, 0, -r)
    # --- intrados de la langue interieure : fond de la fente du rail, bord cache par le carenage, pointe avant, pied de la plaque de bout
    tb = bord_i(FE_I - RF)
    for q in np.radians(np.linspace(0, 90, 6)): dos(FE_I - RF + (RF + r) * math.sin(q), NI - RF + (RF + r) * math.cos(q), -math.sin(q), -math.cos(q))
    for t in np.linspace(NI - RF, tb + RF, 4)[1:-1]: dos(FE_I + r, t, -1, 0)
    for q in np.radians(np.linspace(90, 0, 6)): dos(FE_I - RF + (RF + r) * math.sin(q), tb + RF - (RF + r) * math.cos(q), -math.sin(q), math.cos(q))
    W = np.array(_trace_i(r))[::-1]; paroi = lambda s: float(np.interp(s, W[:, 0], W[:, 1])); q = FE_I - RF - 12; w0, w1 = SU.w_sb(q, bord_i(q) - r), SU.w_sb(S_TIP + r, bord_i(S_TIP + r) - r)
    for s in sorted({round(float(SU.pt(w, bord_i(100.0))[0]), 1) for w in entre(w0, w1)} | {220.0, 160.0}, reverse=True): d = unite([10.0, bord_i(s + 5) - bord_i(s - 5)]); dos(s, bord_i(s) - r, -d[1], d[0])
    q = S_TIP + r; pose(SU.w_sb(q, bord_i(q) - r), bord_i(q) - r, -r, r); pose(SU.w_sb(q, paroi(q)), paroi(q), -r, -r); fin_ = SI + EA - 6; pts = sorted({round(float(s), 1) for s in W[:, 0] if q + 12 < s < fin_} | {round(float(SU.pt(w, paroi(60.0))[0]), 1) for w in entre(SU.w_sb(q + 10, paroi(q)), SU.w_sb(118.0, paroi(100.0)))})
    for s in pts: d = unite([4.0, paroi(s + 2) - paroi(s - 2)]); dos(s, paroi(s), d[1], -d[0])
    for w in entre(SU.w_sb(fin_ + 4, VI + r), ligne(VI + r)): pose(w, VI + r, 0, -r)
    pose(ligne(VI + r), VI + r, rt, -r, "bas", 1.0)
    for t in langue[1:] + [NI] + milieu + [NE, VE - 40, VE - 26, VE - 12]: pose(ligne(t), t, rt, 0, "bas", rt)
    pose(ligne(VE - r), VE - r, rt, r, "bas", 1.0)
    # --- intrados de la langue exterieure : du bord de fuite au fond de la fente du rail
    for w in entre(ligne(VE - r), SU.w_sb(FE_E + r + 4, VE - r)): pose(w, VE - r, 0, r)
    for q in np.radians(np.linspace(90, 0, 4)): dos(FE_E + r + 4 - 4 * math.cos(q), VE - r - 4 + 4 * math.sin(q), -math.cos(q), math.sin(q))
    for t in np.linspace(VE - r - 4, NE + RF, 4)[1:-1]: dos(FE_E + r, t, -1, 0)
    for q in np.radians(np.linspace(90, 0, 6)): dos(FE_E - RF + (RF + r) * math.sin(q), NE + RF - (RF + r) * math.cos(q), -math.sin(q), math.cos(q))
''')
rem('''    w0, w1 = SU.w_l(SU.total(NE - r) - rt, NE - r), SU.w_s(SE + r - Rc, NE - r); pose(w0, NE - r, rt, r, "bas", 1.0)
''', '''    w0, w1 = SU.w_sb(FE_E - RF, NE - r), SU.w_s(SE + r - Rc, NE - r)
''')
rem('next(k for k in range(nb) if g[k] == "bas" and t[k] == NI + r)), ("E", RE, next(k for k in range(nb) if g[k] == "bas" and t[k] == NE - r)', 'next(k for k in range(nb) if g[k] == "bas" and t[k] == NI)), ("E", RE, next(k for k in range(nb) if g[k] == "bas" and t[k] == NE)')
# --- plaque interieure : pied dans l'epaisseur de la peau ; plus de dessous rapporte
i=s.index("def dessous_i():"); j=s.index("def plaque_i():"); s=s[:i]+s[j:]
rem("pied = lambda s, t: SU.bas(s, t) + .05", "pied = lambda s, t: SU.bas(s, t) + (1.1 if s > S_TIP + 4 else .05)      # dans l'epaisseur de la peau d'intrados, sauf devant sa pointe")
rem("+ k, 2.4, lambda s, t: SU.bas(s, t) + .9, SOUS_H) + dessous_i()", "+ k, 2.4, lambda s, t: SU.bas(s, t) + 1.1, SOUS_H)")
# --- bande noire : seulement la ou la plaque exterieure longe le flanc
rem("for s in np.r_[np.linspace(S_AVANT + 1, 206.0, 6), np.linspace(222.0, SU.s_bf(VE) - 1, 5)]]", "for s in np.linspace(S_AVANT + 1, 198.0, 6)]")
# --- meche : la meme que celle de l'aileron
i=s.index("def meche():"); j=s.index("def _tige("); k=s.index("# ================================================================== liste")
s=s[:i]+'''def meche():
    """meche d'electricite statique : la meme que celles de l'aileron (platine et sabot, gaine noire de 1,3 po, brin de 2 mm, bout dore) ; 165 mm, piquee de 25 degres, 5,3 po hors du bord de fuite. [M] +-0,1 po : N2PD, x 191,3"""
    x = 191.3; L = float(G.MECHES["l"]); bf = float(G.a_bf(x)); o, n = G.peau(x, bf + .42, "b")[0], G.norm(x, bf + .42, "b")[0]; t = G.P3(0, 0, -1.0); t = unite(t - (t @ n) * n); M = np.block([[np.stack([t, np.cross(n, t), n], 1), o[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]); g = math.radians(G.MECHES["piquee"]); d = math.cos(g) * t + math.sin(g) * n
    p = FO.bloc(FO.rect(.62, .30, .13), -.012, .035, .012, "alu_brut").T(M @ tra(-.02, 0, 0)) + FO.bloc(FO.rect(.34, .17, .05), .02, .15, .03, "alu_brut").T(M @ tra(-.06, 0, 0))
    return p + revolution([(0, 0), (0, .070), (.05, .085), (1.30, .080), (1.42, .045), (L - .55, .036), (L - .52, .052), (L - .04, .050), (L, .030), (L, 0)], 10, "meche_noire", fins=["meche_noire"] * 5 + ["jaune_vif"] * 4).T(FO.repere(o + n * .10 - t * .12, d))


'''+s[k:]
rem('"Mèche d\'électricité statique du volet", "[M] position, [E] détail"', '"Mèche d\'électricité statique du volet", "[M] N2PD, D-FBNV : comme celles des ailerons"')
# --- joint de tole de l'extrados
i=s.index("def _trait_bout_i():"); j=s.index("LIGNES = [")
s=s[:i]+'''def _trait_bout_i():
    """[M] +-5 mm, N2PD vu de l'arriere : joint fin de l'extrados pres du karman, a 54 mm de lui a la levre et 72 mm au bord de fuite"""
    s1 = SU.s_bf(T0["I"] + 5.0) - 1.0; return vers_h(np.array([SU.pt(SU.w_s(s, t), t) for s, t in zip(np.linspace(118.0, s1, 11), np.linspace(T0["I"] - 8.0, T0["I"] + 5.0, 11))])).tolist()


'''+s[j:]
open(f,"w",encoding="utf8",newline="\n").write(s); print("ok")
