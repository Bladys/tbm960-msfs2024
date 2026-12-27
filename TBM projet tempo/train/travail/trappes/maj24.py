F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
i=s.index("A0, A9, PLI, U_FENTE = "); j=s.index("_f = [tuple(A0")
s=s[:i]+'''A0, A9, PLI = K.A_AVANT, K.A_ARRIERE, K.A_JOINT_PORTE
U_BANDE, U_VOLET, FOND = 1.22, 1.48, .22                                       # fente du bout arriere, dehors : bord de la bande droite et bord du panneau plie, a 1,2 et 1,5 de la charniere sur F-HAHF et sur la video d'un 960 (K.FENTE_PORTE dit 1,80, mesure prise depuis la ligne du ventre) ; profondeur au droit du pli [P] [V]
'''+s[j:]
# --- dedans, derriere le pli : voile et arete releves sur la video
ech('''def porte(c):
''','''def bout(a):
    """Derriere le pli, dedans : haut (sur la bande droite) et bas (arete du panneau plie) du voile en pente, comptes depuis la charniere, et ecart du panneau plie ; releves sur la video d'un 960, camera recalee [V]."""
    i = lambda X, Y: float(np.interp(-a, X, Y)); return i([80.6, 82.5, 85.1, 86.9, 87.28], [1.18, 1.22, 1.25, 1.37, 1.40]), i([80.6, 81.25, 86.5, 86.88], [1.80, 1.70, 1.66, 1.54]), TAN * max(0.0, PLI - a)


def porte(c):
''')
ech("(-85.68, .03, None, 1, 1), (-85.82, .03, None, .9, 1), (-86.38, .03, None, .1, 1), (-86.52, .03, None, 0, 1), (A9, .03, A9 + .10, 0, 1)]","(-86.50, .03, None, 1, 1), (-86.56, .03, None, .9, 1), (-86.82, .03, None, .1, 1), (-86.88, .03, None, 0, 1), (A9, .03, A9 + .10, 0, 1)]          # la rampe arriere est raide et courte [V]")
ech("sommets, G = [], {}  ","sommets, G, gl = [], {}, {}  ")
ech("u[3:7] = [U_CRETE, U_BANDE, U_FENTE, U_FENTE + .08]; hh[5] = Hf - .04; e_ = TAN * max(0.0, PLI - a); hh[4] = max(.06 - LEVRE, (U_BANDE - U_CRETE) / (U_FENTE - U_CRETE) * (g * hh[5] - e_))",
    "hh[5] = Hf - .04; c_, ar, e_ = bout(a); z5 = g * hh[5] - e_; hh[4] = .25 * z5; w4 = .35 * (ar - c_); w5 = ar - c_ - w4; u[3:7] = [c_, c_ + w4, ar, ar + .08]")
ech('''        for k in range(NC if plein else 3):
            uk, ak''','''        if a <= PLI:                                                                                       # le voile garde sa vraie largeur dans la texture : la bande droite s'y ecarte
            c_, ar, e_ = bout(a); z5 = g * (Hf - .04) - e_; w4 = .35 * (ar - c_); w5 = ar - c_ - w4; d5 = math.hypot(w5, .75 * z5) - w5; d4 = d5 + math.hypot(w4, .25 * z5) - w4; gl.update({(i, k): -d4 for k in range(4)}); gl[(i, 4)] = -d5
        for k in range(NC if plein else 3):
            uk, ak''')
ech("arriere = -86.5 < L[i][0] < -85.6","arriere = -86.85 < L[i][0] < -86.45")
ech("- q(.56, z) * lim(-85.82 - a, .56)","- q(.38, z) * lim(-86.50 - a, .38)")
i=s.index("    def nappe(F, V, fin, dec, plat=False):"); j=s.index("    V = [P(j, W[j, 0], W[j, 1], W[j, 2]) for j in range(ns)]",i)
s=s[:i]+'''    gl = {G[q]: d for q, d in gl.items() if q in G}

    def nappe(F, V, fin, dec, W, plat=False):
        T = {j: (W[j, 0], 0.0) if plat else deroule(W[j, 0], W[j, 1]) for f in F for j in f}; UV = [[(T[j][0] + (0 if plat else gl.get(j, 0.0)) + 60 * ile(np.mean([W[t, 1] for t in f])), dec - W[j, 1] - T[j][1]) for j in f] for f in F]; u_ = sorted({j for f in F for j in f}); n_ = {j: i for i, j in enumerate(u_)}; return [V[j] for j in u_], [[n_[j] for j in f] for f in F], UV, fin
'''+s[j:]
ech("piece.ajoute(*nappe(F, V, BLANC, 0))","piece.ajoute(*nappe(F, V, BLANC, 0, W))")
ech("Ve = [P(j, W[j, 0], W[j, 1], 0.0) for j in range(ns)]; fe = [i for i in PL if i >= i0]; SEC = []","Ve = [P(j, W[j, 0], W[j, 1], 0.0) for j in range(ns)]; We = W.copy(); fe = [i for i in PL if i >= i0]; SEC = []")
i=s.index("        a, g, x = L[i][0], L[i][3], (L[i0][0] - L[i][0]) / .30;"); j=s.index("        SEC.append([pt(c, *(w[0], w[2], w[1])) for w in q])",i)
s=s[:i]+'''        a, x, e_, j = L[i][0], (L[i0][0] - L[i][0]) / .30, bout(L[i][0])[2], [G[(i, k)] for k in (3, 4, 5)]; u5 = U_BANDE + (U_VOLET - U_BANDE) * math.sqrt(max(0.0, 1 - (1 - min(x, 1)) ** 2)); a_ = a + (.02 if i == der else 0.0); dos = lambda u: min(FOND, float(np.interp(u, Q[j, 0], Q[j, 2] - np.array([0, 0, e_]))) - .05)      # dos du voile, a 0,05 sous sa face blanche
        q = [(U_BANDE - .015, a_, 0.0), (U_BANDE, a, .015), (U_BANDE, a, dos(U_BANDE)), (u5, a, dos(u5)), (u5, a, .05 - e_), (u5 + .05, a_, -e_)]
        if i == i0: q = [(U_BANDE, a, z) for z in (0.0, .03, .09, .09, .03, 0.0)]
        We[j, 0] = 1.15, U_BANDE, u5; Ve[j[0]] = pt(c, 1.15, 0.0, a_)
'''+s[j:]
ech("piece.ajoute(*nappe(Fe, Ve, NOIR, 200, True))","piece.ajoute(*nappe(Fe, Ve, NOIR, 200, We, True))")
# --- chant : le bout arriere de la fente est ferme par des facettes a part
i=s.index("    m = len(bord); hz = {G[(der, 4)]"); j=s.index("    dz = [0, .028, .008 + PEAU",i)
s=s[:i]+'''    m = len(bord); fond_ = lambda j: Q[j, 2] - .02; an = [[Ve[j] for j in bord]] + [[P(j, *Q[j, :2], fond_(j) if j in {G[(der, k)] for k in (3, 4, 5)} else h) for j in bord] for h in (.02, PEAU)] + [[P(j, *Q[j, :2], fond_(j)) for j in bord], [V[j] for j in bord]]; coin = {G[(der, k)] for k in range(2, 7)}
'''+s[j:]
ech("for r in range(2 if {bord[i], bord[j]} == set(hz) else 0, 4):","for r in range(3 if {bord[i], bord[j]} <= coin else 0, 4):")
ech('''    piece.ajoute(np.vstack([np.array(q) for q in an]), Fc, Uc, Mc)
''','''    piece.ajoute(np.vstack([np.array(q) for q in an]), Fc, Uc, Mc)
    n2, n3, n4, n5, n6 = (bord.index(G[(der, k)]) for k in range(2, 7)); s_ = SEC[-1]; uv = lambda p: (9100 + c * (xch(A9) - c * p[0]) * c, float(p[1]))                       # bout arriere : tranche de la bande, tranche du voile, tranche du panneau plie
    for f, fin in (([an[0][n2], an[1][n2], s_[1], s_[0], an[0][n3]], NOIR), ([an[1][n2], an[2][n2], s_[2], s_[1]], NOIR), ([an[2][n2], an[3][n2], an[3][n3], an[3][n4], an[3][n5], an[3][n6], an[2][n6], s_[4], s_[3], s_[2]], BLANC), ([s_[5], s_[4], an[1][n6], an[0][n6]], NOIR), ([s_[4], an[2][n6], an[1][n6]], NOIR)): piece.ajoute(np.array(f), [tuple(range(len(f)))], [[uv(p) for p in f]], fin)
''')
# --- lames du milieu et de l'arriere : vis et bord bas plus loin de l'axe ; patin sombre ; derniere vis de latte
ech("at=(.66, -x, .182))","at=(.79, -x, .182))"); ech("at=(.66, -x, 0))","at=(.77, -x, 0))")
ech("[(.21, .05), (.86, .05), (1.05, -.14), (1.05, .14 - l), (.86, -l - .05), (.21, -l - .05)] if k == 1","[(.21, .05), (.95, .05), (1.14, -.14), (1.14, .14 - l), (.95, -l - .05), (.21, -l - .05)] if k == 1")
ech("adouci([(.21, .03), (.70, .11), (1.05, -.09), (1.05, .22 - l), (.86, -l - .18), (.21, -l - .03)]","adouci([(.21, .03), (.78, .11), (1.14, -.09), (1.14, .22 - l), (.95, -l - .18), (.21, -l - .03)]")
ech('c=0, fin="acier_nu"); p.v','c=0, fin="acier_phosphate"); p.v'); ech("cadre de caoutchouc et fond gris clair en retrait","cadre de caoutchouc et fond gris sombre en retrait")
ech("np.linspace(-74.05, LATTES[2][1] + .40, 6)","np.linspace(-74.05, LATTES[2][1] + .30, 6)")
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
