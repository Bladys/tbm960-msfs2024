S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"
def rempl(f, L):
    t = open(S + f, encoding="utf-8", newline="").read()
    for a, b in L:
        n = t.count(a)
        if n != 1: raise SystemExit("%s : %d fois : %s" % (f, n, a[:90]))
        t = t.replace(a, b)
    open(S + f, "w", encoding="utf-8", newline="").write(t); print("ecrit", f, len(L))

rempl("pieces_capot.py", [
# bord avant roule : UV en longueur developpee
('''Z = np.c_[haut(S_RACC), np.full(len(haut(S_RACC)), S_RACC)]; n = len(C[0]); L = [longueur(q[:, :2]) for q in C]; V, F, U = [], [], []; av[c] = C[0]''',
'''Z = np.c_[haut(S_RACC), np.full(len(haut(S_RACC)), S_RACC)]; n = len(C[0]); V, F, U = [], [], []; av[c] = C[0]'''),
('''        W = [(l, s - .25 * (i == 0)) for i, (q, m) in enumerate(zip(C, L)) for l, s in zip(m, q[:, 2])] + [(l, S_RACC) for l in longueur(Z[:, :2])]
''',
'''        # UV : longueur le long du bord, la meme pour tous les rangs, et longueur developpee du profil : dans l'arrondi, la station avance bien moins vite que la peau
        T = np.array(C); l_ = longueur(T[len(C) - 3][:, :2]); v_ = np.vstack([np.zeros(n), np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=2), 0)]); lz = longueur(Z[:, :2]); lz = lz * l_[-1] / lz[-1]
        W = [(l, v) for m in v_ for l, v in zip(l_, m)] + [(l, float(np.interp(l, l_, v_[-1] + S_RACC - T[-1][:, 2]))) for l in lz]
'''),
# tole polie : jusqu'a la couture rivetee
('''X_COL = 3.60                                                                    # [P] le poli s'arrete a 3,5 in de l'axe environ sur N330KT et N961PG ; au dela, flancs peints
''',
'''X_COL = 5.95                                                                    # [V] [P] le poli va jusqu'a la couture rivetee, a 0,53 a 0,60 de la demi-largeur de la levre (18:16 a 18:26) ; sur F-HAHF, sa pointe arriere se voit de profil a s 9,2, ce que donne cette largeur ; au dela, flancs peints
'''),
])
