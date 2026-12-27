# bord avant parametre (constat 7), rampe des ecopes, col
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors/src/"
def lit(n): t=open(D+n,encoding="utf-8",newline="").read(); return t.replace("\r\n","\n"),("\r\n" if "\r\n" in t else "\n")
def ecrit(n,t,nl): open(D+n,"w",encoding="utf-8",newline="").write(t.replace("\n",nl))
def rem(t,a,b,k=1): assert t.count(a)==k,(t.count(a),a[:80]); return t.replace(a,b)
# --- cotes
t,nl=lit("cotes_moteur.py")
t=rem(t,"LONGUEUR_MOTEUR = 67.98 ","""# ------------------------------------------------------------------ bord avant du capot, autour du cone
BORD_A0, BORD_KX, BORD_KY = -4.85, 0.0, 0.0      # [E] plan du bord avant : a = BORD_A0 + BORD_KX * x + BORD_KY * y ; fente de 0,50 in derriere un cone droit fini a a = -4,35 (cone incline : -5.3, .0524, .0175)

LONGUEUR_MOTEUR = 67.98 """); ecrit("cotes_moteur.py",t,nl)
# --- capot
t,nl=lit("pieces_capot.py")
t=rem(t,"return .10 + 2.75 * max(0.0, (s - a) / (b - a)) ** 1.35","return .10 + 2.72 * max(0.0, (s - a) / (b - a)) ** 1.65")
t=rem(t,'''def exterieur():
    r = RANGS_AV + RANGS_AR; ri = [s for s in r if s >= S_LEVRE]
    p = _bandes(r, haut, EXT) + _bandes(ri, bas, EXT) + _bouchon(_boucle(haut(.25)), .25, EXT) + _bouchon(_boucle(bas(S_LEVRE)), S_LEVRE, EXT) + _bouchon(_boucle(demi(S_FIN)), S_FIN, EXT)
    return p
''','''R_BORD, S_RACC = .50, 3.05                                                      # [E] rayon du bord avant roule (0,4 a 0,6 in sur 98wab3) ; station ou les rangs inclines rejoignent les rangs droits


def s_bord(x, y):
    """Station du bord avant du capot au point (x, y) : plan BORD_* de cotes_moteur.py."""
    return A_S - (K.BORD_A0 + K.BORD_KX * np.asarray(x, float) + K.BORD_KY * np.asarray(y, float))


@lru_cache(None)
def _grille_av():
    ss = np.arange(.25, 3.3, .25); return ss, np.array([haut(float(s)) for s in ss])


def _rang_av(c, d, r=0.0, f=0.0):
    """Demi-contour (x, y, s) du fuseau avant, cote c, d pouces derriere le plan du bord avant, rentre de r ; f : part du chemin vers la station droite S_RACC."""
    ss, H = _grille_av(); q = H[3]; n = H.shape[1]
    for _ in range(5):
        s = np.clip(s_bord(c * q[:, 0], q[:, 1]) + d, .25, 3.25); s = s + (S_RACC - s) * f; q = np.array([[np.interp(s[j], ss, H[:, j, i]) for i in (0, 1)] for j in range(n)])
    if r:
        t = np.gradient(q, axis=0); m = np.c_[-t[:, 1], t[:, 0]]; m[[0, -1], 0] = 0; m /= np.linalg.norm(m, axis=1)[:, None]; m = m if m[n // 2] @ (np.array([0, -.5]) - q[n // 2]) > 0 else -m; q = q + m * r; q[[0, -1], 0] = 0; s = s_bord(c * q[:, 0], q[:, 1]) + d
    return np.c_[q, s]


def _nez_capot():
    """Bord avant roule du capot, du plan incline jusqu'a la station droite S_RACC, et sa face avant."""
    p = Piece(); R = [(R_BORD * (1 - math.sin(a)), R_BORD * (1 - math.cos(a)), 0) for a in np.radians([90, 75, 60, 45, 30, 15, 0])] + [(R_BORD, 0, .3), (R_BORD, 0, .65)]; av = {}
    for c in (1, -1):
        C = [_rang_av(c, *q) for q in R] + [np.c_[haut(S_RACC), np.full(len(haut(S_RACC)), S_RACC)]]; n = len(C[0]); L = [longueur(q[:, :2]) for q in C]; V, F, U = [], [], []; av[c] = C[0]
        for q in C:
            V += [(c * x, y, A_S - s) for x, y, s in q]
        for i in range(len(C) - 1):
            for j in range(n - 1):
                q = (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j); F.append(q); U.append([(L[a // n][a % n], C[a // n][a % n][2] - .25 * (a // n == 0)) for a in q])
        p = p + Piece().ajoute(V, F, U, EXT)
    B = [(x, y, A_S - s) for x, y, s in av[1]] + [(-x, y, A_S - s) for x, y, s in av[-1][1:-1][::-1]]; return p + Piece().ajoute(B, [tuple(range(len(B)))], [[(x, y) for x, y, _ in B]], EXT)


def exterieur():
    r = [s for s in RANGS_AV if s >= S_RACC] + RANGS_AR; ri = [s for s in r if s >= S_LEVRE]
    p = _bandes(r, haut, EXT) + _bandes(ri, bas, EXT) + _nez_capot() + _bouchon(_boucle(bas(S_LEVRE)), S_LEVRE, EXT) + _bouchon(_boucle(demi(S_FIN)), S_FIN, EXT)
    return p
''')
t=rem(t,'''    R = [(-.2, .72), (.62, .70), (.9, .40), (1.3, e), (2.4, e), (3.6, e), (5.0, e), (6.2, e), (7.4, e + .05), (8.6, e + .1), (9.75, e + .1)]
    H = lambda s: haut(min(s, 5.0)) if s < 5.0 else _av(s)
    S = [np.c_[_boucle(_reduit(_av(max(.25, s)), k, pas)), np.full(len(_boucle(_reduit(_av(max(.25, s)), k, pas))), A_S - s)] for s, k in R]
    out.append(loft(S, INT, bouts=(True, True)))
''','''    B = [(-.4, .56), (0, .56), (.05, .64), (.12, .69), (.20, .71), (.72, .70), (1.0, .42), (1.3, e)]          # bord roule : retour interieur R 0,2, puis cadre noir mat, derriere le plan incline
    R = [(3.6, e), (5.0, e), (6.2, e), (7.4, e + .05), (8.6, e + .1), (9.75, e + .1)]
    S = [np.c_[_boucle(_reduit(_av(s), k, pas)), np.full(len(_boucle(_reduit(_av(s), k, pas))), A_S - s)] for s, k in R]
    n = len(_av(3.6)); i = sorted(set(list(range(0, n, pas)) + [n - 1])); A = [(_rang_av(1, d, k)[i], _rang_av(-1, d, k)[i]) for d, k in B]
    S = [np.vstack([g, (h * [-1, 1, 1])[1:-1][::-1]]) * [1, 1, -1] + [0, 0, A_S] for g, h in A] + S; q = loft(S, INT, bouts=(True, True)); m = len(S[0])
    for k in range(7 * m):
        q.m[k] = EXT if k < 4 * m else "interieur_noir"
    out.append(q)
''')
# --- col
a=t.index('X_COL = 7.35'); b=t.index('NACA = (41.4')
C=t[a:b]
C=rem(C,'X_COL = 7.35\n','X_COL = 3.60                                                                    # [P] le poli s\'arrete a 3,5 in de l\'axe environ sur N330KT et N961PG ; au dela, flancs peints\n')
C=rem(C,'"""Tole polie du creux entre le cone et la levre : couvre-joint central, doublures et vis."""','"""Tole polie du creux entre le cone et la levre, couvre-joint central ; flancs peints, avec une couture fine et trois fixations par cote."""')
C=rem(C,'''        x = abs(float(x)); k = round(x, 4)
        if k not in memo:
            sa = S0 + .047 * x * x; H = [.42 + (sa - .42) * math.sin(math.pi / 2 * i / n1) for i in range(n1)]''','''        k = round(float(x), 4); s0 = float(s_bord(x, -10.2)) + R_BORD - .10; x = abs(float(x))
        if k not in memo:
            sa = S0 + .047 * x * x; H = [s0 + (sa - s0) * math.sin(math.pi / 2 * i / n1) for i in range(n1)]''')
C=rem(C,'''bande(np.linspace(-X_COL, X_COL, 41), -.03, .05)''','''bande(np.linspace(-X_COL, X_COL, 25), -.03, .035)''')
C=rem(C,'''        p = p + bande(np.linspace(c * 5.95 - .15, c * 5.95 + .15, 3), .04, .075)[0] + bande(np.linspace(c * 6.66 - .05, c * 6.66 + .05, 3), .04, .062, fin="gaine_noire")[0]
        for x, js in ((7.02, (2, 5, 9, 13, 16)), (6.38, (17, 19))):
            _, g, m = bande(np.array([c * x - .1, c * x, c * x + .1]), 0, .05)
            for j in js:
                p = p + tete(.17).T(repere(g[1, j] + m[1, j] * .052, m[1, j]))
''','''        p = p + bande(np.linspace(c * 5.95 - .02, c * 5.95 + .02, 3), -.03, .008, fin=EXT)[0]
        for x, js in ((6.45, (5, 11)), (6.35, (18,))):
            _, g, m = bande(np.array([c * x - .1, c * x, c * x + .1]), 0, .05)
            for j in js:
                p = p + tete(.17).T(repere(g[1, j] + m[1, j] * .004, m[1, j]))
''')
t=t[:a]+C+t[b:]
# --- ecopes : arete claire en haut de la joue seulement
t=rem(t,'''nappe([[(s, L(s, y)) for y in yy] for s in (s0, s0 + .05)], c, d1 - .062, d1 + .005, "alu_brut")      # joue interieure et son arete''','''nappe([[(s, L(s, y)) for y in np.linspace(yh, yh - 1.15, 3)] for s in (s0, s0 + .05)], c, d1 - .062, d1 + .005, "alu_brut")      # joue interieure et le haut de son arete''')
ecrit("pieces_capot.py",t,nl)
