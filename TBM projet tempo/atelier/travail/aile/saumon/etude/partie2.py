import tolerie as T
from geo import Piece, somme, revolution, extrusion, boite, cercle, courbe, rot, tra, tessellate_polygon, Vector
from formes import repere, bloc, rect, adouci, rentre, balaye, propre, norme
from cotes_aile import mm

PEINT, NOIR = "fuselage_ext", "interieur_noir"
RAD = math.pi / 180
lin = np.linspace
RV = np.array([0, .2, .42, .68, 1.0, 1.4, 1.9, 2.6, 3.5, 4.7, 6.1, 7.6])      # rangs autour du bord d'attaque


# ================================================================== 2. CONTOURS (q, v)
def v_a(q, a, face):
    """v du point de la peau situe au bras axial a dans la section q"""
    s = lin(0, 1, 701) * (-38 if face == "h" else 38); q = np.atleast_1d(np.asarray(q, float)); a = np.broadcast_to(np.asarray(a, float), q.shape); A = pt(q[:, None], s[None])[..., 2]; return np.array([np.interp(-x, -r[r.argmax():], s[r.argmax():]) for r, x in zip(A, a)])


def uvq(C): C = np.asarray(C, float).reshape(-1, 2); return np.stack([-C[:, 0], C[:, 1]], 1)
def fin_(P, n=5, ferme=False): return np.array(courbe([tuple(p) for p in P], n, ferme))
def tourv(q, v0, v1):
    """points du bord q = constante, de v0 a v1, resserres au bord d'attaque"""
    g = np.sort(np.r_[-RV[1:], RV, v0, v1]); a, b = min(v0, v1), max(v0, v1); g = g[(g > a - 1e-9) & (g < b + 1e-9)]; g = g[np.r_[True, np.diff(g) > .06]]; g[0], g[-1] = a, b; g = g if v1 > v0 else g[::-1]; return np.stack([np.full(len(g), q), g], 1)


Q_BOUDIN, Q_GLACE, Q_MARCHE = G.X_BOUDIN_FIN + .03, 234.52, 239.80      # joints : boudin / piece peinte ; piece peinte / glace [M] N2PD et F-HAHF (deux cameras ajustees ensemble) 234,1 a 234,9, rendu officiel 234,76 a 235,2 ; marche du bord arriere [M] 239,7 a 239,9
A_ARR = -138.35                                        # bord arriere de la piece peinte et de la glace, dessus [M] rendu officiel : -138,24 a -138,5
def a_bas(q): return np.interp(q, [230.7, 235.5, 238.0, 239.2, 240.1, 240.8], [-139.0, -139.05, -139.9, -140.85, -142.2, -143.3])      # bord arriere dessous [M] rangee des vis de N2PD, .45 in derriere
# joint exterieur de la glace, du coin de la marche (dessus) au coin de dessous, par le bord d'attaque [M] N2PD et F-HAHF (EB237651), deux cameras ajustees ensemble : ecart entre les deux photos .02 a .18 in de v -4 a v 6 ; dessus en arriere : rendu officiel
_JO = [(240.35, -8.02), (241.3, -7.65), (242.5, -6.9), (243.7, -5.65), (244.47, -4.5), (245.02, -3.5), (245.5, -2.45), (245.75, -1.75), (245.9, -1.15), (245.99, -.55), (245.98, -.15), (245.87, .2), (245.72, .6), (245.48, 1.2), (245.23, 1.8), (244.9, 2.5), (244.37, 3.5), (243.73, 4.5), (242.99, 5.5), (242.45, 6.1), (241.8, 6.65), (241.15, 7.0)]
JO = fin_(_JO, 3)
_qh, _qb = np.r_[lin(Q_GLACE, Q_MARCHE, 7)], np.r_[lin(Q_GLACE, 240.7, 9)]
_v_marche = float(v_a(Q_MARCHE, A_ARR, "h")[0])
# contour de la glace et de son cadre : bord arriere dessus (vers le bout), marche, joint exterieur, bord arriere dessous (vers le fuselage), joint interieur
COUV = np.concatenate([np.stack([_qh, v_a(_qh, A_ARR, "h")], 1), [(Q_MARCHE + .01, _v_marche - .7), (Q_MARCHE + .02, _v_marche - 1.4), (Q_MARCHE + .10, -7.72)], JO, np.stack([_qb, v_a(_qb, a_bas(_qb), "b")], 1)[::-1], tourv(Q_GLACE, float(v_a(Q_GLACE, a_bas(Q_GLACE), "b")[0]), float(v_a(Q_GLACE, A_ARR, "h")[0]))[1:-1]])
# fenetre transparente en forme de cacahuete [M] N2PD et F-HAHF (EB237651) : les deux releves concordent a .1 in, sauf le bas cote fuselage, vu rasant (.6 in)
FEN = fin_([(235.36, -.25), (235.22, -.75), (235.20, -1.3), (235.27, -2.0), (235.42, -2.75), (235.78, -3.42), (236.42, -3.86), (237.3, -4.07), (238.3, -4.0), (239.3, -3.77), (240.5, -3.5), (241.4, -3.27), (241.85, -3.33), (242.15, -3.62), (242.5, -3.93), (242.9, -4.0), (243.35, -3.76), (243.85, -3.31), (244.35, -2.73), (244.8, -2.06), (245.15, -1.38), (245.37, -.78), (245.44, -.35),
            (245.38, .06), (245.15, .53), (244.65, 1.4), (243.85, 2.57), (242.85, 3.8), (241.98, 4.6), (241.4, 4.85), (241.03, 4.6), (240.77, 3.98), (240.42, 3.5), (239.75, 3.22), (238.6, 3.07), (237.2, 3.12), (236.0, 3.1), (235.32, 2.7), (235.05, 2.0), (235.12, 1.3), (235.38, .7), (235.46, .2)], 3, True)
def bornes_fen(q, C=None):
    """v haut et bas de la fenetre dans la section q (None dehors)"""
    C = FEN if C is None else C; A, B = C, np.roll(C, -1, 0); m = (A[:, 0] > q) != (B[:, 0] > q); v = A[m, 1] + (q - A[m, 0]) / (B[m, 0] - A[m, 0]) * (B[m, 1] - A[m, 1]); return (float(v.min()), float(v.max())) if len(v) >= 2 else None


def raies(C, trous, vs, q0, q1, dq, marge=.16, k=None):
    """lignes du maillage a v constant (fois k(q)), coupees aux bords du domaine (C et trous en (u, v)) ; q0 : premiere place, ou la liste des places"""
    L = []; q = np.asarray(q0, float) if np.ndim(q0) else np.arange(q0, q1 + dq * .5, dq)
    for v in vs:
        P = np.stack([-q, v * (k(q) if k else 1.0) + 0 * q], 1); g = T.dedans(P, C) & (T.distance(P, C) > marge)
        for t in trous: g &= ~T.dedans(P, t) & (T.distance(P, t) > marge)
        bon = lambda p: bool(T.dedans(p[None], C)[0]) and T.distance(p[None], C)[0] > marge and all(not T.dedans(p[None], t)[0] and T.distance(p[None], t)[0] > marge for t in trous)
        for i in np.split(np.arange(len(q)), np.nonzero(np.diff(g.astype(int)))[0] + 1):
            if not g[i[0]] or len(i) < 2: continue
            l = [p for p in P[i]]
            for bout, j in ((0, i[0] - 1), (-1, i[-1] + 1)):      # les bouts sont pousses jusqu'a la marge du bord : pas de grande facette en travers du nez
                if not 0 <= j < len(q): continue
                a, b = l[bout], P[j]
                for _ in range(12): m = (a + b) / 2; a, b = (m, b) if bon(m) else (a, m)
                if np.linalg.norm(a - l[bout]) > .35 * dq: l = [a] + l if bout == 0 else l + [a]
                else: l[bout] = a
            L.append(np.array(l))
    return L


# ================================================================== 3. WINGLET
LQ = np.stack([-LIM[:, 0], LIM[:, 1]], 1); _i = int(np.argmin(np.abs(LQ[:, 1]))); _n = np.nonzero(LQ[:, 0] <= Q_BOUDIN - .02)[0]; LIM_H, LIM_B = LQ[:_n[0] + 1], LQ[_n[-1]:]      # moitie dessus (bord de fuite -> coin du boudin) et dessous (coin -> bord de fuite)
def ecarte(L, d):
    """decale une ligne ouverte (q, v) de d vers le bout d'aile"""
    P = T.decale(uvq(L), d, False); P2 = T.decale(uvq(L), -d, False); P = P if P[:, 0].mean() < P2[:, 0].mean() else P2; return uvq(P)


A_COIN, B_COIN = .90, .42                              # coin avant du sommet : arrondi de .9 in le long de la crete et .6 in le long du bord d'attaque [M] F-HEGM, F-HAHF
def epaisseur(q, f): return np.linalg.norm(pt(q, -f * S._long(q)[0]) - pt(q, f * S._long(q)[1]), axis=-1)
def q_sommet(f, coque=True):
    """crete du sommet a la fraction f de la section (0 bord d'attaque, 1 bord de fuite) ; coque : pied du chant bombe"""
    f = np.asarray(f, float); s = np.minimum(f * 9.7 / A_COIN, 1); c = B_COIN * (1 - np.sqrt(np.maximum(1 - (1 - s) ** 2, 0))); q = QS - .55 * f ** 2.2 - c; return q - (.17 * epaisseur(q, f) if coque else 0)


FS = np.array([0, .0015, .005, .012, .035, .07, .115, .17, .25, .34, .45, .56, .68, .8, .9, 1.0])


def grille_bdf(q0, q1):
    """places le long du bord de fuite, assez serrees pour que le mailleur n'ajoute aucun point entre elles : la longueur de section varie vite (2,5 pour 1) dans le coude, un point ajoute en ligne droite depasserait de 1,5 mm"""
    q = lin(q0, q1, 600); a, b = S._long(q); d = np.maximum(1 / 1.02, np.maximum(np.abs(np.gradient(a, q)), np.abs(np.gradient(b, q))) / 1.86) * (1 + .75 * S.lisse(q, 240.6, 241.6) * (1 - S.lisse(q, 246.4, 248.0))); L = np.r_[0, np.cumsum((d[1:] + d[:-1]) / 2 * np.diff(q))]; return np.interp(lin(0, L[-1], int(math.ceil(L[-1])) + 1), L, q)


def contour_winglet():
    e = .015; h, b = ecarte(LIM_H, .03), ecarte(LIM_B, .03); h[-1] = (Q_BOUDIN, h[-1, 1]); b[0] = (Q_BOUDIN, b[0, 1]); h[0, 1], b[-1, 1] = -S._long(h[0, 0])[0], S._long(b[-1, 0])[1]
    bh = np.stack([lin(Q_BOUDIN, Q_GLACE, 5)[:-1], v_a(lin(Q_BOUDIN, Q_GLACE, 5)[:-1], A_ARR, "h")], 1); bb = np.stack([lin(Q_BOUDIN, Q_GLACE, 5)[:-1], v_a(lin(Q_BOUDIN, Q_GLACE, 5)[:-1], a_bas(lin(Q_BOUDIN, Q_GLACE, 5)[:-1]), "b")], 1)
    k = int(np.argmin(np.abs(COUV[:, 0] - Q_GLACE) + 100 * (np.arange(len(COUV)) < 9))); c = uvq(T.decale(T.direct(uvq(COUV)), e)); s = COUV if T.aire(uvq(COUV)) > 0 else COUV[::-1]      # couverture decalee de e vers l'exterieur, parcourue dans son propre sens
    c = c if T.aire(uvq(COUV)) > 0 else c[::-1]; m = (np.abs(COUV[:, 0] - Q_GLACE) > .01) | (np.arange(len(COUV)) == 0); fin = np.nonzero(m)[0][-1]; c = c[:fin + 2]; c[0, 0] = c[-1, 0] = Q_GLACE
    qt = np.r_[lin(h[0, 0], 252, 14)[1:], lin(252, q_sommet(1.0), 14)[1:]]; su, sl = S._long(qt); qs = q_sommet(FS); a, z = S._long(qs)
    haut = np.concatenate([np.stack([qs, FS * z], 1)[::-1], np.stack([qs, -FS * a], 1)[1:]]); mont = np.stack([grille_bdf(b[-1, 0], float(q_sommet(1.0)))[1:-1]] * 2, 1); mont[:, 1] = S._long(mont[:, 0])[1]; desc = np.stack([mont[::-1, 0]] * 2, 1); desc[:, 1] = -S._long(desc[:, 0])[0]
    return np.concatenate([h, bh + [0, -e], c, (bb + [0, e])[::-1], b, mont, haut, desc])


def kv(q): return np.interp(q, [242, 247, 252, 258, 266], [1.0, .72, .50, .40, .33])      # les rangs du bord d'attaque se resserrent vers le sommet


# places des lignes : serrees dans le coude, ou le bord d'attaque avance de 3 a 4 in par place, larges sur la partie droite
QW = np.r_[np.arange(231.2, 244.3, 1.05), np.arange(244.6, 249.9, .525), 250.4, 251.3, 252.4, 253.7, 255.2, 257.0, 259.0, 261.2, 263.4, 265.4, 266.4]; QC = np.arange(243.6, 251.0, .6)


def winglet():
    C = uvq(contour_winglet()); C = T.propre(C, .02); L = raies(C, [], np.r_[-RV[1:9][::-1], 0, RV[1:9]], QW, None, .7, .135, kv) + raies(C, [], -RV[9:12], QC, None, .6, .3, kv); q = MEPLAT[1:, 0].copy(); q = lin(240.9, 252.6, 13); pl = np.stack([-q, S._long(q)[1] - np.interp(q, MEPLAT[:, 0], MEPLAT[:, 1])], 1)
    return T.tole("SAUMON_WINGLET", Carte(True), C, d0=-.05, maille=(1.05, 1.9), biseau=.012, fin=PEINT, dos=False, aretes=L, pliures=[pl], bord=(1.1, 2.0))


def sommet():
    """chant bombe du sommet, tangent aux deux faces"""
    f = FS[1:]; q = q_sommet(f); su, sl = S._long(q); A, B = pt(q, -f * su), pt(q, f * sl); M, D = (A + B) / 2, (B - A) / 2; up = pt(q + .05, -f * su) - pt(q - .05, -f * su); up /= np.linalg.norm(up, axis=1, keepdims=True); h = (q_sommet(f, False) - q)[:, None]; ph = lin(0, math.pi, 9)
    V = np.stack([M - D * math.cos(p) + up * h * math.sin(p) for p in ph], 1); V[:, 0], V[:, -1] = pt(q - .017, -f * su), pt(q - .017, f * sl);      # le pied couvre le petit biseau du bord de la peau
    n, m = V.shape[:2]; N = np.cross(np.gradient(V, axis=0), np.stack([D * math.sin(p) + up * h * math.cos(p) for p in ph], 1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); N *= np.sign((N[:, m // 2] * up).sum(1))[:, None, None]; F, NN, UV = [], [], []; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))]; w = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(V, axis=1), axis=2), 1)], 1)
    for i in range(n - 1):
        for j in range(m - 1):
            c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; t = np.cross(V[c[1]] - V[c[0]], V[c[3]] - V[c[0]]); c = c if t @ (N[c[0]] + N[c[2]]) > 0 else c[::-1]; F.append([a * m + b for a, b in c]); NN += [N[a, b] for a, b in c]; UV += [(300 + s[a], w[a, b] - w[a, -1] / 2) for a, b in c]
    P0 = pt(np.array([q_sommet(0.0)]), np.array([0.0]))[0]; k = n * m      # eventail du pied du coin avant
    for j in range(m - 1):
        c = [(0, j), (0, j + 1)]; t = np.cross(V[0, j + 1] - V[0, j], P0 - V[0, j]); c = c if t @ N[0, j] > 0 else c[::-1]; F.append([c[0][1], c[1][1], k]); NN += [N[0, c[0][1]], N[0, c[1][1]], (N[0, j] + N[0, j + 1]) / 2]; UV += [(300, w[0, c[0][1]] - w[0, -1] / 2), (300, w[0, c[1][1]] - w[0, -1] / 2), (300 - np.linalg.norm(P0 - V[0, 0]), 0)]
    o = T._objet("SAUMON_SOMMET", np.vstack([V.reshape(-1, 3), P0]), F, NN, UV, [PEINT] * len(F)); o["ouvert"] = 1; return o


def nappe(P, fin, vers=None, dec=0.0):
    """grille (n, m, 3) -> Piece ouverte orientee du cote du vecteur (ou du champ) vers"""
    P = np.asarray(P, float); n, m = P.shape[:2]; Li = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; Lj = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); F, UV = [], []
    for i in range(n - 1):
        for j in range(m - 1):
            c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; X = [P[k] for k in c]; t = np.cross(X[2] - X[0], X[3] - X[1])
            if vers is not None and t @ (vers[i, j] if np.ndim(vers) == 3 else np.asarray(vers, float)) < 0: c = c[::-1]
            F.append([a * m + b for a, b in c]); UV.append([(dec + Lj[a, b], Li[a]) for a, b in c])
    p = Piece().ajoute(P.reshape(-1, 3), F, UV, fin); p.sens = True; return p


def bord_fuite():
    """chant du bord de fuite (3,3 mm), juste derriere le plan des deux tranches"""
    q = grille_bdf(float(ecarte(LIM_B, .03)[-1, 0]), float(q_sommet(1.0))); q[0], q[-1] = 239.95, q[-1] + .05; su, sl = S._long(q); A, B = pt(q, -su), pt(q, sl); t = (A - pt(q, -su + .2)); t /= np.linalg.norm(t, axis=1, keepdims=True); d = (B - A); return nappe(np.stack([A - .012 * t + .004 * d, B - .012 * t - .004 * d], 1), PEINT, (0, 0, -1))


# ================================================================== 4. PIECE DE BORD D'ATTAQUE, CADRE, GLACE
def bord():
    q = lin(Q_BOUDIN, Q_GLACE - .02, 5); C = np.concatenate([np.stack([q, v_a(q, A_ARR, "h")], 1), tourv(Q_GLACE - .02, float(v_a(Q_GLACE, A_ARR, "h")[0]), float(v_a(Q_GLACE, a_bas(Q_GLACE), "b")[0]))[1:-1], np.stack([q, v_a(q, a_bas(q), "b")], 1)[::-1], tourv(Q_BOUDIN, float(v_a(Q_BOUDIN, a_bas(Q_BOUDIN), "b")[0]), float(v_a(Q_BOUDIN, A_ARR, "h")[0]))[1:-1]]); C = uvq(C)
    return T.tole("SAUMON_BORD", BOUT, C, d0=-.05, maille=(1.3, 1.5), biseau=.012, fin=PEINT, fin_dos=NOIR, aretes=raies(C, [], np.r_[-RV[1:10][::-1], 0, RV[1:10]], 231.7, 234.0, 1.1, .3), bord=(1.3, 1.6))


def cadre():
    C = T.decale(T.direct(uvq(COUV)), -.018); W = uvq(FEN); return T.tole("SAUMON_CADRE", BOUT, C, [W], d0=-.024, maille=(1.0, 1.35), biseau=.007, fin=PEINT, dos=False, aretes=raies(C, [W], np.r_[-RV[1:11][::-1], 0, RV[1:11]], 235.0, 245.6, .6, .135), bord=(.9, 1.4))


def glace():
    C = T.decale(T.direct(uvq(FEN)), .25); C = C[::2]; return T.tole("SAUMON_GLACE", BOUT, C, d0=-.06, d1=-.028, maille=(.85, 1.1), biseau=.01, fin="verre_feu", fin_dos="verre_feu", dos=False, aretes=raies(C, [], np.r_[-RV[1:9][::-1], 0, RV[1:9]], 235.6, 245.2, .8, .2), bord=(.8, 1.2))


def ruban(L, d, e=.12, bord=(1.0, 2.0), ferme=False, fin="joint_noir"):
    """bande de mastic de largeur 2e sous un joint, a la profondeur d ; une seule face, on ne la voit que par la fente"""
    C = T.serre(T.propre(T.direct(uvq(L))) if ferme else uvq(L), *bord, ferme); W = T._dehors(C, ferme); X = np.stack([BOUT.point(C - e * W, d), BOUT.point(C + e * W, d)], 1); N = BOUT.normale(C)[:, None]
    if ferme: X, N = np.concatenate([X, X[:1]]), np.concatenate([N, N[:1]])
    return nappe(X, fin, np.broadcast_to(N, X.shape))


def fonds_joints():
    """fonds des joints : noir entre l'aile et le bout d'aile et le long du boudin ; mastic pale autour de la glace et derriere la piece peinte [M] N2PD, N960DH : filet a peine plus sombre que la peinture"""
    lh, lb = LIM_H.copy(), LIM_B.copy(); lh[0] += .25 * (lh[1] - lh[0]); lb[-1] += .25 * (lb[-2] - lb[-1])      # les rubans s'arretent avant le bord de fuite
    p = [ruban(lh, -.066, .14), ruban(lb, -.066, .14), ruban(COUV, -.030, .10, (1.0, 1.6), True, "joint_blanc")]
    for a, f in ((lambda q: A_ARR + 0 * q, "h"), (a_bas, "b")): q = lin(Q_BOUDIN - .05, Q_GLACE - .2, 5); p.append(ruban(np.stack([q, v_a(q, a(q), f)], 1), -.030, .10, fin="joint_blanc"))
    g = tourv(Q_BOUDIN - .02, float(v_a(Q_BOUDIN, G.BOUDIN_H(230.7) - .3, "h")[0]), float(v_a(Q_BOUDIN, G.BOUDIN_B(230.7) - .3, "b")[0])); p.append(ruban(g, -.058)); p = somme(p); p.sens = True; return p


# ================================================================== 5. COMPARTIMENT NOIR, CLOISON
FENX = uvq(T.decale(T.direct(uvq(FEN)), .28))          # bord de l'ouverture du compartiment, cache sous le cadre


def serre_nez(v0, v1, n):
    """n places de v0 a v1, resserrees autour du bord d'attaque (v = 0)"""
    v = lin(v0, v1, 200); w = 1 + 3.5 * np.exp(-(v / 1.1) ** 2); L = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2)]; return np.interp(lin(0, L[-1], n), L, v)


def compartiment():
    """coque interieure noire : levre continue sous le bord de la fenetre, puis peau interieure et paroi arriere ; elle deborde des deux bouts de la fenetre. On ne voit jamais l'interieur de l'aile."""
    C = T.propre(T.direct(uvq(FEN)), .02); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([C, C[:1]]), axis=0), axis=1))]; x = lin(0, L[-1], 53)[:-1]; C = np.stack([np.interp(x, L, np.r_[C[:, i], C[0, i]]) for i in (0, 1)], 1); W = T._dehors(C, True); m = BOUT.normale(C)
    A = np.stack([BOUT.point(C + r * W, d) for r, d in ((-.03, -.066), (.30, -.080), (.30, -.215))]); A = np.concatenate([A, A[:, :1]], 1); V = np.concatenate([-m, -m[:1]]); c0 = A[0, :-1].mean(0); p = nappe(A, NOIR, np.stack([V, c0 - A[1]])[:, :-1])
    q0, q1 = FENX[:, 0].min(), FENX[:, 0].max(); ar = lambda q: np.interp(q, [235, 239.8, 241.0, 245.4], [-139.75, -139.95, -142.95, -143.15]); R = []
    q = np.r_[233.7, 234.3, q0 + .02, q0 + .12, q0 + .30, q0 + .62, 236.1, 237.4, 238.8, 240.0, 241.0, 242.0, 243.2, 244.2, q1 - .42, q1 - .16, q1 - .02, 246.05]; m0, m1 = FENX[FENX[:, 0].argmin(), 1], FENX[FENX[:, 0].argmax(), 1]
    for x in q:
        b = bornes_fen(x, FENX) or ((m0 - .03, m0 + .03) if x < 240 else (m1 - .03, m1 + .03)); a = float(ar(x)); vh, vb = float(v_a(x, a, "h")[0]), float(v_a(x, a, "b")[0]); h0, b0 = max(b[0], vh + .6), min(b[1], vb - .6)
        H = pt(np.full(7, x), serre_nez(h0, vh, 7), -.17); B = pt(np.full(7, x), serre_nez(vb, b0, 7), -.17); R.append(np.concatenate([H, H[-1:] + (B[:1] - H[-1:]) * .5, B]))
    R = np.array(R); mil = R.mean(1, keepdims=True); p = p + nappe(R, NOIR, (mil - R)[:-1, :-1]); F = []; V = []
    for i, s in ((0, 1), (len(q) - 1, -1)): P = R[i]; m = P.mean(0); V.append(np.vstack([P, m])); k = len(P); F.append([(j, (j + 1) % k, k) for j in range(k)])
    for P, f, vers in zip(V, F, (1, -1)):
        g = [t if np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])[0] * vers > 0 else t[::-1] for t in f]; p = p + Piece().ajoute(P, g, [[(P[i][2] + 500 * vers, P[i][1]) for i in t] for t in g], NOIR)
    # seuil devant le phare : pan noir qui monte du bord bas de la fenetre jusque devant le cadre, dont il cache le bas [M] ligne relevee dans N2PD ; pente [E]
    x = lin(-3.05, 2.9, 7); B = np.stack([x, -1.455 - .046 * x, 0 * x + .05], 1) @ M_PHARE[:3, :3].T + M_PHARE[:3, 3]; q = B[:, 0]; A = pt(q, np.array([(bornes_fen(k) or (0, 2.6))[1] - .02 for k in q]), -.095); C = B - .22 * M_PHARE[:3, 1]; p = p + nappe(np.stack([A, B, C]), NOIR, (0, 1, 1))
    p.sens = True; return p


# repere commun de la cloison et du feu : X vers l'arriere, Y vers le haut, Z vers le bout ; origine au bord avant du socle, dans le plan de la cloison
# [M] pose du feu dans N2PD (38 points, 1,6 px) et F-HAHF (26 points, .2 px), ajustees ensemble ; le bord avant de la cloison, leve dans les deux photos, tombe dans ce meme plan (accord .06 in) et contre la glace
R_FEU = np.array([[.00155, -.14019, .99012], [-.05332, .98871, .14007], [-.99858, -.05301, -.00594]]); O_FEU = np.array([241.563, 4.396, -138.725])
U_C, V_C, AV = R_FEU[:, 2], R_FEU[:, 1], -R_FEU[:, 0]; O_C = O_FEU + .03 * U_C
ARC = np.array([(1.80, .72), (1.41, 1.42), (.84, 2.18), (.51, 2.51), (.27, 2.70), (.02, 2.85), (-.26, 2.95), (-.54, 2.99), (-.83, 2.96), (-1.08, 2.85), (-1.26, 2.67), (-1.39, 2.45), (-1.47, 2.2), (-1.53, 1.85)])      # bord avant (hauteur, avant) [M] : arc releve dans les deux photos, retenu a la face interieure de la glace
def dans_cloison(h, a, t=0.0): h, a = np.asarray(h, float), np.asarray(a, float); return O_C + h[..., None] * V_C + a[..., None] * AV + np.asarray(t, float)[..., None] * U_C


def section_cloison(d):
    """section de la peau (a la hauteur d) par le plan de la cloison, en (hauteur, avant), de l'arriere dessus a l'arriere dessous"""
    v = np.r_[lin(-8.5, -2, 9), lin(-1.6, 1.6, 13), lin(2, 8.5, 9)]; q = np.full(len(v), 241.5)
    for _ in range(12): q = q - (pt(q, v, d) - O_C) @ U_C
    X = pt(q, v, d) - O_C; return np.stack([X @ V_C, X @ AV], 1)


def cloison():
    s = section_cloison(-.13); c = np.array(courbe([tuple(x) for x in ARC], 3, False)); hh, hb = s[:9], s[-9:]; haut = [(float(np.interp(-a, -hh[::-1, 1], hh[::-1, 0])), a) for a in (-.3, -1.8, -4.2)]; bas = [(float(np.interp(-a, -hb[:, 1], hb[:, 0])), a) for a in (-4.2, -1.8, -.3)]
    k = (c[:, 0] < np.interp(-c[:, 1], -hh[::-1, 1], hh[::-1, 0], left=9)) & (c[:, 0] > np.interp(-c[:, 1], -hb[:, 1], hb[:, 0], left=-9)); c = c[k]; P = np.concatenate([haut[::-1], c, bas[::-1]]); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = V_C, AV, np.cross(V_C, AV), O_C; plaque = extrusion([tuple(x) for x in P], -.03, .03, fin="composite_noir").T(M)
    jonc = balaye([tuple(x) for x in dans_cloison(c[:, 0], c[:, 1])], .075, 6, "joint_noir"); trous = []      # jonc de caoutchouc en U sur la tranche avant ; deux rangs de trous
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    for r, dec in ((.24, 0), (.42, .5)):
        n = 15; x = (np.arange(n) + .3 + dec * .8) * L[-1] / n; Q = np.stack([np.interp(x, L, c[:, 0]), np.interp(x, L, c[:, 1])], 1); D = np.stack([np.interp(x + .05, L, c[:, 0]) - np.interp(x - .05, L, c[:, 0]), np.interp(x + .05, L, c[:, 1]) - np.interp(x - .05, L, c[:, 1])], 1); D /= np.linalg.norm(D, axis=1, keepdims=True); N = np.stack([D[:, 1], -D[:, 0]], 1); N = np.where(((Q * N).sum(1) > 0)[:, None], -N, N); Q = Q + r * N
        for sg in (1, -1): trous += [disque(.030, 6, "fond_vis").T(repere(X, sg * U_C, AV)) for X in dans_cloison(Q[:, 0], Q[:, 1], np.full(n, sg * .042))]
    return plaque, jonc, somme(trous)


def disque(r, n, fin, z=0.0):
    a = np.arange(n) * 2 * math.pi / n; V = np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1); p = Piece().ajoute(V, [tuple(range(n))], [[(x + 5, y + 5) for x, y, _ in V]], fin); p.sens = True; return p


# ================================================================== 6. VIS
def tete(d, fin="visserie", h=.0165, n=12):
    """tete fraisee cruciforme affleurante, creux de l'empreinte .006 in (la peau n'est pas percee dessous)"""
    r = d / 2; l, w = .62 * r, .15 * r; E = [(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)]; C = cercle(0, 0, r, n); P = C + E[::-1]; tri = tessellate_polygon([[Vector((*x, 0)) for x in C], [Vector((*x, 0)) for x in E[::-1]]]); F, U = [], []
    for t in tri:
        s = (P[t[1]][0] - P[t[0]][0]) * (P[t[2]][1] - P[t[0]][1]) - (P[t[1]][1] - P[t[0]][1]) * (P[t[2]][0] - P[t[0]][0])
        if abs(s) > 1e-12: t = tuple(t) if s > 0 else tuple(t)[::-1]; F.append(t); U.append([P[i] for i in t])
    m = len(P); V = [(x, y, h) for x, y in P] + [(x, y, 0.0) for x, y in C] + [(x, y, h - .006) for x, y in E]; F += [(i, m + i, m + (i + 1) % n, (i + 1) % n) for i in range(n)]; U += [[(i * .1 + 3, .02), (i * .1 + 3, 0), (i * .1 + 3.1, 0), (i * .1 + 3.1, .02)] for i in range(n)]; k = m + n; q = len(F); F += [(k + 1, k + 4, k + 7, k + 10), (k, k + 1, k + 10), (k + 11, k, k + 10)][:0] + [tuple(k + i for i in range(12))]; U += [[(x + 6, y) for x, y in E]]
    p = Piece().ajoute(V, F, U, [fin] * q + ["fond_vis"]); p.sens = True; return p


def coupelle(n=12, k=1.0, m=9):
    """rondelle cuvette (14,5 mm) affleurante et sa vis cruciforme, acier brun sombre [M] N2PD, N960DH ; k : echelle"""
    r = revolution([(0.0, .285 * k), (.013, .272 * k), (.0105, .185 * k)] if n > 10 else [(.004, .285 * k), (.012, .185 * k)], n, "acier_sombre"); r.sens = True; return r + tete(.35 * k, "acier_sombre", .0175, m)


def pose(P, d=0.0, carte=BOUT): return T.reperes(carte, uvq(P), d)
# places [M] : N2PD, rendu officiel et F-HAHF concordent a .4 in ; dessous : N2PD seulement
VIS_BORD = [(231.33, -2.54), (231.12, -5.36), (231.2, 1.5), (231.2, 4.6)]
VIS_GLACE = [(234.88, -3.12), (234.98, -6.25), (239.93, -5.8), (240.85, -7.42), (244.9, -3.27), (234.88, 1.95), (234.95, 4.75), (243.76, 4.12), (239.25, 5.15), (240.62, 6.2)]


def vis_joint():
    a = np.asarray(G.VIS_SAUMON); P = []
    for f in "hb":
        L = LIM_H if f == "h" else LIM_B; X = pt(L[:, 0], L[:, 1]); o = np.argsort(X[:, 2]); q = np.interp(a, X[o, 2], L[o, 0]) + .35; P += list(zip(q, v_a(q, a, f)))
    g = np.isclose(np.resize(a, len(P)), a[5]); return T.seme(coupelle(10, 1.0, 8), pose([p for p, i in zip(P, g) if not i])) + T.seme(coupelle(10, 1.2, 8), pose([p for p, i in zip(P, g) if i]))      # memes rondelles cuvettes ; la sixieme est plus grande [M] N2PD, face interieure du winglet
