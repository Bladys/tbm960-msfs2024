"""Cinquieme serie : joints du capot (bas des portes, joint avant de biais, joint arriere incline), loquets, vis, livree et 960 releves sur quatre photos calees (F-HAHF, N330KT, N960DH a gauche ; N961PG et F-HAHF a droite). A n'executer qu'une fois (copie d'avant : neuf_avant8)."""
import os, sys
sys.argv = ["x"]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corrige3.py"), encoding="utf-8").read().split("A, B = F(")[0])
C = F("src/pieces_capot.py")
C.r("yd = lambda s: -6.12 - (s - 32.0) * .031                                                                    # bas des portes", "yd = lambda s: -5.71 - (s - 32.0) * .0272                                                                  # bas des portes, sur quatre photos calees a 0,1 in pres")
C.r("yj = lambda s: 2.13 - .065 * (s - 25.5)                                                                     # joint horizontal du capot avant, derriere l'echappement (video, 19:33) ; devant, il suit l'axe", "yj = lambda s: 2.45 - .030 * (s - 31.5)                                                                     # joint horizontal du capot avant, derriere l'echappement ; devant, il suit l'axe")
C.r("sj = lambda y: 31.54 + .03 * y                                                                             # joint avant, releve sur la photo", '''S_BIAIS, K_BIAIS = 32.67, .0565                                                                           # joint avant : plan de biais, 2,4 in plus en arriere a droite qu'a gauche (N961PG et F-HAHF a droite, trois avions a gauche, vue de dessus)
sx = lambda x: S_BIAIS - K_BIAIS * x                                                                       # station du joint avant a l'abscisse x (> 0 a gauche)
sar = lambda y: np.maximum(69.40, 69.65 + .039 * np.asarray(y, float))                                     # joint arriere, incline de 2,2 deg : +0,65 in en haut (quatre photos)


@lru_cache(None)
def _profil_joint():
    d, L = _coupe(32.7); return np.maximum.accumulate(-d[:, 1]), d[:, 0], L, d[:, 1]


def sj(y, c=1):
    """Station du joint avant a la hauteur y, cote c."""
    h, x, _, _ = _profil_joint(); return float(sx(c * np.interp(-y, h, x)))


def sl(l, c=1):
    """Station du joint avant a la longueur curviligne l depuis le sommet."""
    _, x, L, _ = _profil_joint(); return sx(c * np.interp(l, L, x))


def sarl(l):
    """Station du joint arriere a la longueur curviligne l."""
    d, L = _coupe(69.8); return sar(np.interp(l, L, d[:, 1]))''')
# --- decoupe
C.r("def panneaux():\n", '''def _biais(poly, x0, x1, fin=EXT):
    """Prisme dont le profil (s, y) change lineairement de x0 a x1 : poly(x) rend le contour, toujours avec les memes points."""
    P0, P1 = poly(x0), poly(x1); p = _prisme(P0, x0, x1, fin); s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip([(-(A_S - q[0]), q[1]) for q in P0], [(-(A_S - q[0]), q[1]) for q in P0[1:] + P0[:1]])); n = len(P0)
    for k, (x, P) in enumerate(((x1, P1), (x0, P0))):
        for i, (s_, y) in enumerate(P[::-1] if s < 0 else P):
            p.v[k * n + i] = (x, y, A_S - s_)
    return p


def _deux_cotes(G, D, B=60.0, e=.002, fin=EXT):
    """Prisme de profil G (s, y) a gauche (x > 0) et D a droite, de meme nombre de points."""
    g = _prisme(G, 0, 1, fin); n = len(G); P = [(-(A_S - q[0]), q[1]) for q in G]; r = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0; G, D = (G[::-1], D[::-1]) if r else (G, D)
    V = [(x, y, A_S - s) for x, Q in ((B, G), (e, G), (-e, D), (-B, D)) for s, y in Q]; F, U, M = [], [], []
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    for k, Q in ((0, G), (3, D)):
        X = [(-(A_S - s), y) for s, y in Q]
        for t in tessellate_polygon([[Vector((a, b, 0)) for a, b in X]]):
            a, b, c = t; q = (X[b][0] - X[a][0]) * (X[c][1] - X[a][1]) - (X[b][1] - X[a][1]) * (X[c][0] - X[a][0])
            if abs(q) < 1e-12: continue
            if (q < 0) != (k == 3): b, c = c, b
            F.append((k * n + a, k * n + b, k * n + c)); U.append([X[i] for i in (a, b, c)]); M.append(fin)
    X = [(-(A_S - s), y) for s, y in G]; h = (B, e, -e, -B)
    for k in range(3):
        arc, dec = 0.0, 4000.0 + 1000 * k
        for i in range(n):
            j = (i + 1) % n; l = math.dist(X[i], X[j])
            if arc > 9.0: arc = 0.0; dec += 30.0
            F.append((k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j)); U.append([(dec + arc, h[k]), (dec + arc, h[k + 1]), (dec + arc + l, h[k + 1]), (dec + arc + l, h[k])]); M.append(fin); arc += l
    return Piece().ajoute(np.array(V), F, U, M)


def panneaux():
''')
C.entre("    B = 60.0; ya, yb = yj(DEC_S), yj(sj(yj(31.5)))", "    for nom, q in P.items():\n", '''    B, J = 60.0, JEU; ya = yj(DEC_S); ar = lambda y, j: float(sar(y)) + j; zb = yd(69.4)
    porte = lambda x: [(sx(x) + J, yd(sx(x)) + J), (ar(zb, -J), zb + J), (ar(B, -J), B), (sx(x) + J, B)]
    av_inf = lambda c: [(-5, -J), (DEC_S, -J), (DEC_S, ya - J), (sj(2.45, c) - J, yj(sj(2.45, c)) - J)] + [(sj(y, c) - J, y) for y in (-2.0, -5.0, -8.0, -10.0)] + flanc_joint(-J, c) + [(-5, -B)]      # le decrochement tombe dans la decoupe d'echappement
    def inf(c):
        s = sj(yd(32), c); return [(s + J, yd(s) - J), (ar(-9, -J), zb - J), (ar(-9, -J), -B)] + flanc_joint(J, c)[::-1] + [(sj(y, c) + J, y) for y in (-10.0, -8.0)]
    P = dict(CAPOT_AV_SUP=_biais(lambda x: [(-5, J), (DEC_S, J), (DEC_S, ya + J), (sx(x) - J, yj(sx(x)) + J), (sx(x) - J, B), (-5, B)], -B, B), CAPOT_AV_INF=_deux_cotes(av_inf(1), av_inf(-1)), PORTE_G=_biais(porte, X_BANDE + J, B), PORTE_D=_biais(porte, -B, -X_BANDE - J),
             BANDE_CENTRALE=_biais(lambda x: [(sx(x) + J, 0), (ar(0, -J), 0), (ar(B, -J), B), (sx(x) + J, B)], -X_BANDE + J, X_BANDE - J), CAPOT_INF=_deux_cotes(inf(1), inf(-1)),
             VIROLE_AR=_prisme([(ar(-9, J), -B), (80, -B), (80, B), (ar(B, J), B), (ar(-6.41, J), -6.41)], -B, B))
''')
# --- joint du ventre et du flanc : un trace par cote
C.r("_jt = _pchip([-6, -3, 0, 3, 6, 10, 12, 14, 16, 18, 20, 22, 24, 26, 27, 28], [34.97, 35.26, 35.35, 35.26, 34.97, 34.32, 33.93, 33.5, 33.05, 32.6, 32.15, 31.75, 31.42, 31.22, 31.18, 31.21])", "_jt = {1: _pchip([-6, -3, 0, 3, 6, 10, 12, 14, 16, 18, 20, 22, 24, 26, 27, 28, 30], [34.97, 35.26, 35.35, 35.26, 34.97, 34.32, 33.93, 33.5, 33.05, 32.62, 32.24, 31.95, 31.76, 31.65, 31.61, 31.58, 31.55]),\n       -1: _pchip([-6, -3, 0, 3, 6, 10, 12, 14, 16, 18, 20, 24, 28, 30], [34.97, 35.26, 35.35, 35.26, 34.97, 34.34, 34.08, 33.94, 33.87, 33.84, 33.83, 33.82, 33.81, 33.80])}")
C.entre("@lru_cache(None)\ndef ligne_joint():", "def sur_ventre(p, c=1):", '''@lru_cache(None)
def ligne_joint(c=1):
    """Joint avant du capot inferieur, cote c : colonnes t (arc depuis l'axe du ventre), s, |x|, y. Arc doux sous le ventre (photo de face 3l95vt), vertical sur le flanc (photos de cote), ou il rejoint a y = -12 le joint de biais sj."""
    s1 = sj(-12.0, c); te = float(_coupe(s1)[1][-1] - abscisse(s1, y=-12.0)); G = []
    for t in np.r_[np.arange(0, T_COIN - .4, .75), T_COIN, np.arange(T_COIN + .75, te - .4, .75), te]:
        s = s1 if t == te else float(_jt[c](t)); d, L = _coupe(s); G.append((t, s, *(float(np.interp(L[-1] - t, L, d[:, i])) for i in (0, 1))))
    return np.array(G)


def joint_av(x, c=1):
    """Station du joint avant sous le ventre, a l'abscisse |x|."""
    G = ligne_joint(c); G = G[G[:, 0] <= T_COIN]; return float(np.interp(abs(x), G[:, 2], G[:, 1]))


def joint_fl(y, c=1):
    """Station du joint avant sur le flanc, a la hauteur y."""
    G = ligne_joint(c); G = G[G[:, 0] >= T_COIN]; return float(np.interp(y, G[:, 3], G[:, 1])) if y < -12.0 else sj(y, c)


def flanc_joint(j, c=1, n=22):
    """Profil (s + j, y) du joint sur le flanc, de y = -12 jusque sous le ventre ; toujours n + 1 points."""
    G = ligne_joint(c); G = G[G[:, 0] >= T_COIN]; y0 = float(G[0, 3]); return [(float(np.interp(y, G[:, 3], G[:, 1])) + j, float(y)) for y in np.linspace(-12.0, y0, n)] + [(float(G[0, 1]) + j, -60.0)]


''')
C.entre("    G = ligne_joint(); G = G[G[:, 0] <= T_COIN]; x1, y1 = G[-1, 2:]; y1 += .03 * (j > 0)", "def outils_ventre():", '''    G, D = ((lambda q: q[q[:, 0] <= T_COIN])(ligne_joint(c)) for c in (1, -1)); y1 = float(G[-1, 3]) + .03 * (j > 0)      # les deux panneaux ne se touchent pas dans l'epaisseur, au changement de coupe
    return extrusion([(-D[-1, 2], 26.0), (G[-1, 2], 26.0)] + [(x, s + j) for _, s, x, _ in G[::-1]] + [(-x, s + j) for _, s, x, _ in D[1:]], -30, y1, fin=EXT).T(Q_PLAN)


''')
C.r("if s >= joint_av(joint_long(A_S - s))); S = np.r_[s0, np.arange(36.0, 69.0, 1.5), 69.3]", "if s >= joint_av(joint_long(A_S - s), c)); S = np.r_[s0, np.arange(36.0, 69.0, 1.5), 69.4]")
# --- raidisseurs : ils suivent les deux joints
C.entre("    for s0, s1 in ((32.25, 33.6), (67.7, 69.05)):\n", "    return p\n", '''    n = 13; F_ = np.linspace(0, 1, n); rive = lambda s, f: abscisse(s, x=4.9) + (abscisse(s, y=yd(s) + .2) - abscisse(s, x=4.9)) * f
    for bord in ("av", "ar"):
        l = [rive(32.7 if bord == "av" else 69.5, f) for f in F_]; R = [[(lambda s: (s, rive(s, f)))(float(sl(q, c) + k if bord == "av" else sarl(q) - k)) for f, q in zip(F_, l)] for k in ((.72, 2.07) if bord == "av" else (1.60, .25))]; p = p + nappe(R, c, EP - .02, .30, f)
    s0 = sj(yd(32), c) + .72; ss = np.linspace(s0, 69.15, 14); p = p + nappe([[(s, abscisse(s, y=yd(s) + .2 + k)) for k in (0, 1.5)] for s in ss], c, EP - .02, .30, f)
    # demi-charniere en primaire vert
    s0, s1 = float(sx(c * 3.4)) + .60, float(sar(14.9)) - .40; p = p + nappe([[(s, abscisse(s, x=3.40 + k)) for k in (0, 1.55)] for s in np.linspace(s0, s1, 12)], c, EP - .02, .30, "primaire_vert") + somme([rivet(.10, "primaire_vert").T(repere(pt(s, abscisse(s, x=4.25), c, .29), -normale(s, abscisse(s, x=4.25), c))) for s in np.arange(s0 + .7, s1 - .1, 1.75)])
''')
# --- encadrement et joint rouge
C.entre("        for s0, s1, dev in ((30.9, 31.95, 1), (69.4, 70.4, -1)):\n", "        L = longueur(T); m = int(L[-1] / 1.57)\n", '''        n = 21; F_ = np.linspace(0, 1, n); mont = lambda s, f: abscisse(s, x=3.0) + (abscisse(s, y=yd(np.clip(s, 32, 69.4)) - .6) - abscisse(s, x=3.0)) * f
        def rang(k, dev):
            """Rangee a k pouces du joint avant (dev > 0) ou arriere, vers l'arriere."""
            return [(lambda s: (s, mont(s, q)))(float(sl(mont(32.7, q), c) if dev > 0 else sarl(mont(69.6, q))) + k) for q in F_]
        for k0, k1, dev in ((-.64, .41, 1), (.10, 1.10, -1)):
            p = p + nappe([rang(k0, dev), rang(k1, dev)], c, EP - .02, .26, *(("composite_noir", f) if dev > 0 else (f,)))
            kb = k1 if dev > 0 else k0; G = [rang(kb - dev * k, dev) for k in (0, .12)]; p = p + (nappe(G, c, EP, 1.20, f) + nappe(G, c, 1.18, 3.5, "composite_noir") if dev > 0 else nappe(G, c, EP, 1.75, "primaire_vert"))
        sb = sj(yd(32), c); se = float(sar(-6.7)); ss = np.linspace(sb - .34, se + .8, 15); p = p + nappe([[(s, abscisse(s, y=yd(np.clip(s, 32, 69.4)) - .12 - k)) for k in (0, 1.1)] for s in ss], c, EP - .02, .26, "primaire_vert")
        # bourrelet rouge continu : montant avant, seuil, montant arriere
        lh, lb = abscisse(32.1, x=3.0), abscisse(32.1, y=yd(32) + .75); A = [pt(float(sl(l, c)) + .50, l, c, .40) for l in np.linspace(lh, lb, 22)] + [ny(sb + .50, yd(sb) + .16, c, .40)]; B = [ny(s, yd(s) + .16, c, .40) for s in np.linspace(sb + 1.5, se - .9, 18)]
        D = [ny(se - .08, yd(se) + .16, c, .40)] + [pt(float(sarl(l)) - .08, l, c, .40) for l in np.linspace(abscisse(69.4, y=yd(69.4) + .75), abscisse(69.4, x=3.0), 24)]
        T = coude(A + B + D, .30); r_ = r_ + balaye(T, .285, 12, "silicone_rouge", lg=10.0)
        for s0, s1, n_ in ((sb + .21, sb + 6.1, 5), (62.2, se - .1, 5)):                                     # il affleure dans la fente, aux deux coins du bas et le long du montant arriere
            r_ = r_ + nappe([[(s, abscisse(s, y=yd(s) + k)) for k in (-.026, .026)] for s in np.linspace(s0, s1, n_)], c, .05, .30, "silicone_rouge")
        r_ = r_ + nappe([[(sb + s, abscisse(sb + s, y=yd(sb + s) + k)) for k in (-h, h + .01)] for s, h in ((.41, .045), (.66, .050), (1.66, .040), (2.76, .012))], c, -.004, .05, "silicone_rouge")
        r_ = r_ + nappe([[(float(sarl(l)) + k, l) for l in np.linspace(abscisse(69.4, x=X_BANDE + .1), abscisse(69.4, y=yd(69.4)), 15)] for k in (-.026, .026)], c, .05, .30, "silicone_rouge")
''')
C.r("if s > 67.5: continue ", "if s > 67.9: continue "); C.r("if 34 < s < 67.5 else", "if s > sb + 2.4 else"); C.r("1.16 if s < 34 else 1.40", "1.16 if s < sb + 2.4 else 1.40")
C.entre("    X = lambda x, y, s: repere(ps(x, y, s), (1, 0, 0), (0, 0, -1))                                  # cornet d'angle", "    return p, r_\n", "")
# --- visserie : hauteurs et stations relevees sur les photos redressees
C.r("for y in (-8.03, -15.28, -21.3):", "for y in (-7.68, -15.10, -21.3):"); C.r("a, b = joint_fl(y) - .5, joint_fl(y) + .5", "a, b = joint_fl(y, c) - .5, joint_fl(y, c) + .5"); C.r("a, b = joint_av(x) - .5, joint_av(x) + .5", "a, b = joint_av(x, c) - .5, joint_av(x, c) + .5")
C.r('''        for y in (-9.8, -15.0, -21.6):                                                                               # joint arriere
            v("CAPOT_INF", 68.7, abscisse(68.7, y=y), c, .24); v("VIROLE_AR", 69.95, abscisse(69.95, y=y), c, .24)
        v("VIROLE_AR", 69.66, abscisse(69.66, y=3.70), c, .16)
''', '''        for y in (-9.05, -17.35, -22.6):                                                                             # joint arriere : rien derriere lui sur les photos
            v("CAPOT_INF", 68.75, abscisse(68.75, y=y), c, .24)
        v("VIROLE_AR", 70.28, abscisse(70.28, y=3.60), c, .16)
''')
C.r('("SUP", 31.0, 3.17), ("INF", 30.92, .20))', '("SUP", sj(3.97, c) - .74, 3.97), ("INF", sj(.83, c) - .80, .83))'); C.r('("SUP", 25.75, 2.42)', '("SUP", 25.75, 2.92)')
C.r("_aplat(c, [(30.51, yj(30.6) - .13, 30.65, yj(30.6) + .02)]", "_aplat(c, [(sj(2.4, c) - 1.03, yj(30.6) - .13, sj(2.4, c) - .89, yj(30.6) + .02)]")
C.r("np.arange(33.0, 69.2, 2.76):", "np.arange(33.4, 69.8, 2.76):")
C.r('v("CAPOT_AV_SUP", 31.3, abscisse(31.3, x=7.7), c, .22); v("BANDE_CENTRALE", 32.5, abscisse(32.5, x=1.7), c, .22); v("BANDE_CENTRALE", 68.7, abscisse(68.7, x=1.7), c, .22)', 'q = sj(10.5, c) - .74; v("CAPOT_AV_SUP", q, abscisse(q, y=10.5), c, .24); q = float(sx(c * 1.7)) + .5; v("BANDE_CENTRALE", q, abscisse(q, x=1.7), c, .22); v("BANDE_CENTRALE", 69.6, abscisse(69.6, x=1.7), c, .22)')
C.r('v("CAPOT_AV_SUP", 31.4, .001, 1, .22)', 'v("CAPOT_AV_SUP", 32.05, .001, 1, .22)')
# --- loquets : a droite, la porte est plus courte et n'a pas d'event
C.r("S0, S1, Y0, l, h, e = 58.63, 60.40, -.93, .785, 1.05, .075", "S0, S1, Y0, l, h, e = 58.60, 60.40, -.30, .785, 1.05, .075")
C.r("out[nom] = somme([loquet(c, s, yd(s) + 2.10 + k, sens) for s, sens, k in ((35.9, 1, 0), (64.7, -1, .12))]) + attache(c) + event_porte(c)", "a, m, z = (35.9, 50.3, 64.7) if c > 0 else (38.9, 51.9, 65.0); out[nom] = somme([loquet(c, s, yd(s) + 2.10 + k, sens) for s, sens, k in ((a, 1, 0), (z, -1, .12))]) + attache(c, m)\n        if c > 0: out[nom] = out[nom] + event_porte(c)")
C.r("q = plaque(1, 64.6, -20.0, np.linspace(-2.1, 2.1, 5), np.linspace(-2.2, 2.2, 6), -.016, .02, EXT, 0.0); l = abscisse(65.9, y=-18.6)", "q = plaque(1, 65.45, -20.6, np.linspace(-2.2, 2.2, 5), np.linspace(-2.45, 2.45, 6), -.016, .02, EXT, 0.0); l = abscisse(66.7, y=-19.2)")
C.r("pose_vis(Piece(), 65.9, l, 1, .24).T(tra(*(normale(65.9, l, 1) * .016)))", "pose_vis(Piece(), 66.7, l, 1, .24).T(tra(*(normale(66.7, l, 1) * .016)))")
C.ecrit()
D = F("src/decors.py"); D.r('s=64.6, u=None, y=-16.75, l=4.2, h=1.75', 's=65.45, u=None, y=-16.95, l=4.25, h=1.40'); D.ecrit()
# ================================================================== livree : F-HAHF, photo redressee sur la peau
P = F("src/peindre_moteur.py"); import re
def ligne_(nom, val):
    n = len(re.findall(r"(?m)^%s = \[.*$" % nom, P.t)); assert n == 1, nom; P.t = re.sub(r"(?m)^%s = \[.*$" % nom, lambda m: "%s = %s" % (nom, val), P.t); P.k += 1
ligne_("ROUGE_HAUT", "[(-1.0, 1.78), (4.3, 2.58), (6.0, 2.87), (8.0, 3.14), (18.5, 4.38), (30.0, 5.72), (32.5, 6.02), (34.0, 6.20), (36.0, 6.41), (38.0, 6.58), (40.0, 6.73), (42.0, 6.86), (44.0, 6.96), (46.0, 7.05), (48.0, 7.13), (50.0, 7.17), (52.0, 7.16), (54.0, 7.07), (55.0, 6.97), (56.0, 6.85), (57.0, 6.70), (58.0, 6.51), (59.0, 6.27), (60.0, 5.99), (61.2, 5.62)]")
ligne_("ROUGE_BAS", "[(-1.0, -1.03), (4.3, -.33), (6.0, -.10), (8.0, .16), (18.0, 1.48), (25.0, 2.40), (32.5, 3.34), (34.0, 3.52), (36.0, 3.74), (38.0, 3.95), (40.0, 4.14), (42.0, 4.33), (44.0, 4.51), (46.0, 4.69), (48.0, 4.86), (51.0, 5.08), (55.0, 5.31), (58.0, 5.47), (61.2, 5.61), (64.0, 5.72)]")
ligne_("BLANC_ARGENT", "[(17.6, 4.0), (20.3, 1.35), (22.2, .15), (24.1, -1.25), (26.1, -2.72), (27.0, -3.40), (29.0, -4.98), (31.0, -6.32), (33.0, -7.42), (35.0, -8.35), (37.0, -9.16), (39.0, -9.92), (41.0, -10.61), (43.0, -11.24), (44.5, -11.68), (46.0, -12.09), (48.0, -12.63), (50.0, -13.12), (52.0, -13.56), (55.0, -14.15), (74.0, -18.0)]")
ligne_("CRETE", "[(-2.0, -11.05), (6.0, -10.97), (7.5, -10.83), (8.9, -10.66), (10.5, -10.72), (12.0, -10.99), (14.0, -11.46), (16.0, -11.95), (18.0, -12.42), (20.0, -12.87), (24.0, -13.74), (26.0, -14.16), (28.0, -14.54), (30.0, -14.87), (32.0, -15.12), (34.0, -15.25), (37.0, -15.29), (40.0, -15.21), (42.0, -15.08), (44.0, -14.91), (46.0, -14.70), (48.0, -14.45), (50.0, -14.15), (52.0, -13.84), (54.0, -13.54), (56.0, -13.23), (58.0, -12.91), (60.0, -12.59), (62.0, -12.26), (64.0, -11.92), (66.0, -11.57), (69.3, -11.02), (74.0, -10.46)]")
ligne_("COIN_ROUGE", "[(40.0, -11.90), (44.0, -11.27), (46.0, -10.94), (48.0, -10.62), (50.0, -10.31), (52.0, -9.99), (54.0, -9.67), (56.0, -9.36), (58.0, -9.07), (60.0, -8.79), (62.0, -8.53), (64.0, -8.28), (66.0, -8.03), (69.3, -7.59), (74.0, -6.67)]\nDIAG_HAUT = [(5.2, 62.75), (4.9, 66.55), (3.4, 70.65), (1.7, 73.75), (-.3, 78.15)]                          # (y, s) : trainee claire qui part du bas arriere de la porte et passe sur le fuselage ; memes points que decoration.py\nDIAG_BAS = [(5.2, 62.75), (4.0, 65.15), (2.3, 67.45), (.3, 70.35), (-1.4, 73.45), (-5.4, 80.45)]")
P.r("L = 9.6; ds = np.where(x > 0, s - 49.25, 58.85 - s); pente = np.where(x > 0, .085, -.085); v = y - np.where(x > 0, .95, .95 + .085 * L) - pente * ds", "L = 9.6; ds = np.where(x > 0, s - 51.6, 63.2 - s); pente = np.where(x > 0, .062, -.040); v = y - np.where(x > 0, 2.36, 2.78) - pente * ds")
P.r("bande = np.where((s < 59.2),", "bande = np.where((s < 61.2),"); P.r("* (s > 42.5)", "* (s > 43.0)")
P.r('    u, w = np.abs(s - 69.87), y - 2.51; fleche', '''    def cote_diag(L_):                                                                                   # distance signee, positive vers l'arriere, a une ligne s = f(y)
        q = sorted(L_); f_ = lambda t: np.interp(t, [a for a, _ in q], [b for _, b in q]); p_ = (f_(y + .4) - f_(y - .4)) / .8; return (s - f_(y)) / np.sqrt(1 + p_ * p_)
    diag = cov(np.minimum(cote_diag(DIAG_BAS) * -1, cote_diag(DIAG_HAUT))) * ((y < 5.2) & (s > 62.7) & (y > -5.4)); arriere = np.clip((s - 53.0) / 1.0, 0, 1)      # le filet du ventre, gris le long du blanc, devient blanc entre le rouge et le noir
    u, w = np.abs(s - 70.28), y - 3.92; fleche''')
P.r('("gris", cov(FILET * .5 - np.abs(crete + FILET * .5))), ("noir"', '("gris", cov(FILET * .5 - np.abs(crete + FILET * .5))), ("blanc", cov(FILET * .5 - np.abs(crete + FILET * .5)) * arriere), ("blanc", diag), ("noir"')
P.ecrit()
K_ = F("src/coque_lointaine.py"); K_.t = K_.t.replace("31.54, 44.5", "31.5, 44.5").replace("17.0, 31.54, 50.0", "17.0, 31.5, 50.0"); K_.k += 1; K_.ecrit()
