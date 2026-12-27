# -*- coding: utf-8 -*-
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]); s=s.replace(a,b)
ech('''A0, A9, PLI, U_FENTE = K.A_AVANT, K.A_ARRIERE, K.A_JOINT_PORTE, K.FENTE_PORTE
''','''A0, A9, PLI, U_FENTE = K.A_AVANT, K.A_ARRIERE, K.A_JOINT_PORTE, K.FENTE_PORTE
U_CRETE, U_BANDE, FOND = 1.18, U_FENTE - .24, .22                             # bout arriere : arete interieure et bord exterieur de la bande droite, profondeur de la fente au droit du pli [V] [P]
''')
ech('''    X = [66.68, 67.5, 71.0, 71.8, 78.4, 80.7]; f1 = np.interp(-a, X, [1.15, .90, .90, 1.15, 1.15, 2.32]); r1 = np.interp(-a, X, [1.56, 1.12, 1.12, 1.56, 1.56, 2.72])''','''    X = [66.68, 67.5, 71.0, 71.8]; f1 = np.interp(-a, X, [1.15, .90, .90, 1.15]); r1 = np.interp(-a, X, [1.56, 1.12, 1.12, 1.56])''')
ech('float(np.interp(-a, X[:4], [h, 1.08, 1.08, h]))','float(np.interp(-a, X, [h, 1.08, 1.08, h]))')
ech('''(-78.4, PLI + .10, PLI, PLI - .10)]
    L += passage(q1, q2, 0) + [(-85.68, .03, None, 1, 1),''','''(-78.4, PLI + .10, PLI, PLI - .10, PLI - .25)]
    L += [q for q in passage(q1, q2, 0)[:5]] + [(-83.66, .975, None, 1, 1)] + passage(q1, q2, 0)[5:] + [(-85.68, .03, None, 1, 1),''')
ech('''    nl, NC = len(L), 15; ip = next(i for i, q in enumerate(L) if q[0] == PLI); PL = [i for i, q in enumerate(L) if q[4]]; sommets, G = [], {}                # G[(file, colonne)] : indice ; colonne "D" : bord droit de la fente
''','''    nl, NC = len(L), 15; ip = next(i for i, q in enumerate(L) if q[0] == PLI); i0 = ip - 1; der = nl - 1; PL = [i for i, q in enumerate(L) if q[4]]; sommets, G = [], {}                # G[(file, colonne)] : indice ; la fente commence a la file i0
    # derriere la file i0 : colonnes 0 a 4 = bande de charniere, restee droite ; 5 a 14 = panneau plie, ecarte de TAN * (PLI - a) ; entre 3 et 6, dedans, le voile en pente qui les joint
''')
ech('''        S_ = max(.55, u0 + .055) if a > -79 else U_FENTE if i <= ip else U_FENTE - .025; T_ = (u0 + S_) / 2 if a > -79 else max(.9, u0 + .22)
''','''        S_ = max(.55, u0 + .055) if a > -79 else 1.08; T_ = (u0 + S_) / 2
''')
ech('''H, H, (1 - s2) * H, s2 * H, 0, 0, 0]
''','''H, H, (1 - s2) * H, s2 * H, 0, 0, 0]
        if plein and i >= i0: u[3:7] = [U_CRETE, U_BANDE, U_FENTE, U_FENTE + .08]; hh[5] = Hf - .04; e_ = TAN * max(0.0, PLI - a); hh[4] = max(.07 - LEVRE, (U_BANDE - U_CRETE) / (U_FENTE - U_CRETE) * (g * hh[5] - e_))
''')
ech('''            som((i, k), uk, ak, LEVRE + min(hh[k], g * (Hf if k < 8 else H)))
        if plein and i > ip: som((i, "D"), U_FENTE + .025, a, LEVRE)
        elif plein: G[(i, "D")] = G[(i, 2)]
    der = nl - 1; col = lambda i, k: G[(i, "D" if k == 2 else k)]
    bord = [G[(0, k)] for k in range(NC)] + [G[(i, 14)] for i in PL[1:]] + [col(der, k) for k in range(13, 1, -1)] + [G[(i, "D")] for i in PL[-2::-1] if i > ip] + [G[(ip, 2)]] + [G[(i, 2)] for i in range(ip + 1, nl)] + [G[(der, 1)], G[(der, 0)]] + [G[(i, 0)] for i in range(nl - 2, 0, -1)]
''','''            som((i, k), uk, ak, LEVRE + (hh[4] if k == 4 and i >= i0 else g * hh[5] if k == 5 and i >= i0 else min(hh[k], g * (Hf if k < 8 else H))))
    bord = [G[(0, k)] for k in range(NC)] + [G[(i, 14)] for i in PL[1:]] + [G[(der, k)] for k in range(13, -1, -1)] + [G[(i, 0)] for i in range(nl - 2, 0, -1)]
''')
ech('''        if i < ip: F += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan)
        else: F.append((col(i, 2), G[(i, 3)], G[(j, 3)], col(j, 2)))
        for k in range(3, NC - 1):''','''        F += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan)
        for k in range(3, NC - 1):''')
ech('''    flap = {G[(i, k)] for i in PL if i > ip for k in list(range(3, NC)) + ["D"]}; P = lambda j, u, a, v: pt(c, u, v - (TAN * max(0.0, PLI - a) if j in flap else 0.0), a); W = Q.copy()
''','''    flap = {G[(i, k)] for i in PL if i > ip for k in range(5, NC)}; P = lambda j, u, a, v: pt(c, u, v - (TAN * max(0.0, PLI - a) if j in flap else 0.0), a); W = Q.copy()
''')
ech('''    def nappe(F, V, fin, dec):
        UV = [[(W[j, 0] + 60 * ile(np.mean([W[t, 1] for t in f])), dec - W[j, 1]) for j in f] for f in F]''','''    def nappe(F, V, fin, dec):
        glisse = lambda j: .8 * TAN * max(0.0, PLI - W[j, 1]) if j in flap else 0.0                           # place du voile en pente dans la texture
        UV = [[(W[j, 0] + glisse(j) + 60 * ile(np.mean([W[t, 1] for t in f])), dec - W[j, 1]) for j in f] for f in F]''')
ech('''    # peau exterieure : memes bords, trois files suffisent au milieu
    Fe = []; cols = lambda i: list(range(3, NC)) if i in (0, der) else [3, 8, 14]
''','''    # peau exterieure : memes bords, trois files suffisent au milieu ; derriere le pli elle s'arrete de part et d'autre de la fente, dont le bout avant est arrondi [V]
    Fe = []; cols = lambda i: list(range(3 if i < i0 else 5, NC)) if i in (0, der) else [3, 8, 14] if i < i0 else [5, 8, 14]; Ve = [P(j, W[j, 0], W[j, 1], 0.0) for j in range(ns)]; fe = [i for i in PL if i >= i0]; SEC = []
    for i in fe:
        a, g, x = L[i][0], L[i][3], (L[i0][0] - L[i][0]) / .30; e_ = TAN * max(0.0, PLI - a); u5 = U_BANDE + (U_FENTE - U_BANDE) * math.sqrt(max(0.0, 1 - (1 - min(x, 1)) ** 2)); a_ = a + (.02 if i == der else 0.0); v4, v5 = Q[G[(i, 4)], 2], Q[G[(i, 5)], 2] - e_
        s2, e2 = max(.03, min(FOND, v4 - .05)), min(FOND, v5 - .04); q = [(U_BANDE - .015, a_, 0.0), (U_BANDE, a, .015), (U_BANDE, a, s2), (u5, a, e2), (u5, a, .05 - e_), (u5 + .05, a_, -e_)]
        if i == i0: q = [(U_BANDE, a, z) for z in (0.0, .03, FOND, FOND, .03, 0.0)]
        SEC.append([pt(c, *(w[0], w[2], w[1])) for w in q]); Ve[G[(i, 4)]], Ve[G[(i, 5)]] = SEC[-1][0], SEC[-1][5]
''')
ech('''        if i < ip: Fe += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan); d0, d1 = [G[(i, k)] for k in cols(i)], [G[(j, k)] for k in cols(j)]
        else: d0, d1 = [col(i, k) for k in [2] + cols(i)], [col(j, k) for k in [2] + cols(j)]
        Fe += couture(d0, d1, plan) if len(d0) != len(d1) else [(d0[n], d0[n + 1], d1[n + 1], d1[n]) for n in range(len(d0) - 1)]
    Ve = [P(j, W[j, 0], W[j, 1], 0.0) for j in range(ns)]; piece.ajoute(*nappe(Fe, Ve, NOIR, 200))
''','''        Fe += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan); d0, d1 = [G[(i, k)] for k in cols(i)], [G[(j, k)] for k in ([3, 4, 8, 14] if j == i0 else cols(j))]
        if i >= i0: Fe.append((G[(i, 3)], G[(i, 4)], G[(j, 4)], G[(j, 3)]))
        Fe += couture(d0, d1, plan) if len(d0) != len(d1) else [(d0[n], d0[n + 1], d1[n + 1], d1[n]) for n in range(len(d0) - 1)]
    piece.ajoute(*nappe(Fe, Ve, NOIR, 200))
    # la fente : deux levres, un fond noir mat (le dos du voile), et le dessus du panneau plie qui depasse de plus en plus
    Ff, Uf, Mf = [], [], []; pr = [np.r_[0, np.cumsum([math.dist(q[k], q[k + 1]) for k in range(5)])] for q in SEC]
    for n in range(len(fe) - 1):
        for k in range(5):
            f = [(n, k), (n, k + 1), (n + 1, k + 1), (n + 1, k)]; f = f if n else f[:1] * (k != 2) + f[1:] if k != 2 else [(0, 2), (1, 3), (1, 2)]
            Ff.append([6 * p + r for p, r in f]); Uf.append([(5000 + pr[p][r], -L[fe[p]][0]) for p, r in f]); Mf.append(NOIR if k in (0, 4) else "interieur_noir")
    piece.ajoute(np.array(SEC).reshape(-1, 3), Ff, Uf, Mf)
''')
ech('''    m = len(bord); an = [[Ve[j] for j in bord], [P(j, *Q[j, :2], .02) for j in bord], [P(j, *Q[j, :2], PEAU) for j in bord], [P(j, *Q[j, :2], Q[j, 2] - .02) for j in bord], [V[j] for j in bord]]
''','''    m = len(bord); hz = {G[(der, 4)]: (.015, .03), G[(der, 5)]: (.05, .10)}; an = [[Ve[j] for j in bord], [P(j, *Q[j, :2], hz.get(j, (.02,))[0]) for j in bord], [P(j, *Q[j, :2], hz.get(j, (0, PEAU))[1]) for j in bord], [P(j, *Q[j, :2], Q[j, 2] - .02) for j in bord], [V[j] for j in bord]]
''')
ech('''arc, dec = 0.0, 3000.0; fente = {G[(i, 2)] for i in range(ip, nl)} | {G[(i, 'D')] for i in PL if i >= ip}          # les deux levres de la fente sont noires [P]
''','''arc, dec = 0.0, 3000.0
''')
ech('''        for r in range(4): Fc.append((r * m + i, r * m + j, (r + 1) * m + j, (r + 1) * m + i));''','''        for r in range(2 if {bord[i], bord[j]} == set(hz) else 0, 4): Fc.append((r * m + i, r * m + j, (r + 1) * m + j, (r + 1) * m + i));''')
ech('''Mc.append(NOIR if r < 2 or (bord[i] in fente and bord[j] in fente) else BLANC)''','''Mc.append(NOIR if r < 2 else BLANC)''')
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
