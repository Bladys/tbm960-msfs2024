import sys
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/cabine/src/fuselage/"
def patch(f, L):
    b = open(R + f, "rb").read(); crlf = b"\r\n" in b; s = b.decode("utf-8").replace("\r\n", "\n")
    for a, n in L:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, n)
    open(R + f, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8")); print(f, len(L), "remplacements", "crlf" if crlf else "lf")

patch("pieces_fus_vitrage.py", [
# ---- fentes noires des hublots
("""    P = np.stack([k.point((C - v - .08 * W)[::4], -.34), k.point((C + (l - .02)[:, None] * W)[::4], fond + .05)]); N = np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), P[1] - P[0]); N *= np.sign((N[0] * (P[0] - P[0].mean(0))).sum())      # dos, un point sur quatre
    return G + [nappe_boucle(P, N[None], T.longueur(C[::4]), np.array([600, 603.0]), ["gris_boitier"])]""",
"""    P = np.stack([k.point(C - v - .08 * W, -.34), k.point(C + (l - .02)[:, None] * W, fond + .05)]); N = np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), P[1] - P[0]); N *= -np.sign((N[0] * (P[0] - P[0].mean(0))).sum())      # dos : memes points que le conge et que le trou de la garniture, sinon ses cordes ressortent de la garniture en fentes noires ; face tournee vers la vitre, seul cote d'ou on l'apercoit (filet sombre autour de la vitre teintee)
    return G + [nappe_boucle(P, N[None], T.longueur(C), np.array([600, 603.0]), ["gris_boitier"])]"""),
# ---- glace droite
("""FOND_DROITE, FOND_DROITE_BAS = [(.28, -1.55), (.74, -2.65)], [(-.10, -1.30), (.56, -2.60)]
""",
"""FOND_DROITE, FOND_DROITE_BAS = [(.28, -1.55), (.62, -2.22), (.80, -2.46), (.98, -2.57)], [(-.10, -1.30), (.38, -2.10), (.62, -2.41), (.90, -2.565)]
E_DROITE = 1.18                                     # bord commun de l'embrasure et du trou de la garniture : l'embrasure s'y arrondit sans collerette ni marche [P] hls_vyb
"""),
("""def cadre_droite(k, c):
    b = leger(k, c, .022, 3.8); W = T._dehors(b); N = (k.point(b + .3 * W) - k.point(b)) / .3; bas = np.clip((-N[:, 1] - .45) / .3, 0, 1); lev = .35 + .25 * np.clip(-N[:, 2], 0, 1) + .05 * bas - .13 * np.clip(N[:, 1], 0, 1); un = np.ones(len(b)); w = bas[:, None, None]
    tete = np.stack([np.stack([-.05 * un, -.10 * un], 1), np.stack([-.11 * un, -.37 * un], 1), np.stack([-lev, -.50 * un], 1)], 1); suite = np.broadcast_to(np.array(FOND, float), (len(b), len(FOND), 2))
    r = np.concatenate([tete, (1 - w) * np.array(FOND_DROITE) + w * np.array(FOND_DROITE_BAS), suite], 1); r[:, 3:, 0] += HAUT_DROITE * np.clip((N[:, 1:2] - .25) / .4, 0, 1); return anneau(k, b, r, [GRIS] + [CREME] * (4 + len(FOND)))
""",
"""def bord_droite(k, c):
    \"\"\"stations de l'embrasure de la glace droite : contour, vecteurs vers le dehors, normales dans H, relevement du haut (fondu dans les coins). Les memes points servent au trou de la garniture\"\"\"
    b = leger(k, courbe(c), .010, 2.4, plan=.012); W = T._dehors(b); N = (k.point(b + .3 * W) - k.point(b)) / .3; h = np.clip((N[:, 1] - .20) / .5, 0, 1); return b, W, N, HAUT_DROITE * h * h * (3 - 2 * h)


def trou_droite(carte, bord=.03):
    \"\"\"trou a percer dans la garniture du poste autour de la glace droite, dans la carte de cette garniture : apres l'arrondi de bord de la tole, sa face vue s'arrete point pour point sur le bord de l'embrasure (cadre_droite)\"\"\"
    k, c = F.contour("vitre_droite"); b, W, _, h = bord_droite(k, c); R = b + (E_DROITE + h)[:, None] * W; return T.decale(T.direct(carte.de_theta(np.stack([T.tour(k.theta(R[:, 0], R[:, 1])), R[:, 1]], 1))), -bord)


def cadre_droite(k, c):
    b, W, N, h = bord_droite(k, c); bas = np.clip((-N[:, 1] - .45) / .3, 0, 1); lev = .35 + .25 * np.clip(-N[:, 2], 0, 1) + .05 * bas - .13 * np.clip(N[:, 1], 0, 1); un = np.ones(len(b)); w = bas[:, None, None]
    tete = np.stack([np.stack([-.05 * un, -.10 * un], 1), np.stack([-.11 * un, -.37 * un], 1), np.stack([-lev, -.50 * un], 1)], 1); suite = np.broadcast_to(np.array([(E_DROITE, -F.GARNI), (E_DROITE - .09, -F.GARNI + .13)]), (len(b), 2, 2))
    r = np.concatenate([tete, (1 - w) * np.array(FOND_DROITE) + w * np.array(FOND_DROITE_BAS), suite], 1); r[:, 3:, 0] += h[:, None]; return anneau(k, b, r, [GRIS] + [CREME] * 8)
"""),
# ---- montant du pare-brise : lisere d'appret entre le joint et l'habillage
("""    for e, d in ((w - .08, 0 * a - .30), (w + .10, 0 * a - .56),""", """    for e, d in ((w - .08, 0 * a - .11), (w + .10, 0 * a - .56),"""),
("""    \"\"\"habillage interieur du montant : tranche noire jusqu'a .56 in,""", """    \"\"\"habillage interieur du montant : tranche noire de la peau (son dos vert se voyait du siege pilote) jusqu'a .56 in,"""),
])

patch("pieces_fus_cabine.py", [
("""def normales_grille(G, boucle=True):""",
"""def lisse_ligne(P, k=4):
    \"\"\"ligne brisee repassee par une courbe lisse (Catmull-Rom) qui garde tous ses points : k troncons par segment ; P (n, d), d quelconque\"\"\"
    P = np.asarray(P, float); A = np.r_[2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]; t = (np.arange(k) / k)[:, None]; Q = []
    for i in range(len(P) - 1): a, b, c, d = A[i:i + 4]; Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(Q + [P[-1:]])


def coins_coupes(P, n=2):
    \"\"\"contour ferme dont les coins sont coupes n fois au quart (Chaikin) : 4 fois plus de points pour n = 2\"\"\"
    P = np.asarray(P, float)
    for _ in range(n): Q = np.roll(P, -1, 0); P = np.stack([.75 * P + .25 * Q, .25 * P + .75 * Q], 1).reshape(-1, P.shape[1])
    return P


def normales_grille(G, boucle=True):"""),
# ---- garniture autour de la glace droite
("""        else: q = ouverture(k, "vitre_droite"); q[:, 0] -= _voisin("pieces_fus_vitrage", "HAUT_DROITE", 0.0) * np.clip((k.point(q)[:, 1] - 25.0) / 2.0, 0, 1); t = [q]          # bord haut releve, comme la collerette du voisin, de HAUT_DROITE le long de la paroi [M] F-HAHF, N330KT, N961PG""",
"""        else: td = _voisin("pieces_fus_vitrage", "trou_droite"); t = [td(k) if td else ouverture(k, "vitre_droite")]          # point pour point le bord de l'embrasure du voisin, releve en haut le long de la paroi [M] F-HAHF, N330KT, N961PG"""),
# ---- murs bas
("""haut, bas in ((G_, "G", mur_g, y_jg, [(-150.1, -172, 11, .45), (-172, -195.24, 4, .45), (bord_pc, AR, 9, 1.3)], [(-150.1, -172, 11, .45), (-172, -195.24, 4, .45), (bord_pc, AR, 9, 1.3)]),""",
"""haut, bas in ((G_, "G", mur_g, y_jg, [(-150.1, -172, 11, .45), (-172, -195.24, 4, .45), (bord_pc, AR, 9, .45)], [(-150.1, -172, 11, .45), (-172, -195.24, 4, .45), (bord_pc, AR, 9, .45)]),"""),
("""b0 = (lambda y: a0) if a0 else (lambda y: float(bord_pc(y)) - .02); p += plaque(np.array([[(lambda a: (c * g(y, a), y, a))(b0(y) + (a1 - b0(y)) * s) for s in S_] for y in (YP + .02, -11.6, yb + .02)]), (c * (.4 if a0 else .6), 0, 0), "garniture_noire")""",
"""b0 = (lambda y: a0) if a0 else (lambda y: float(bord_pc(y)) - .02); B_ = np.array([[(lambda a: (c * g(y, a), y, a))(b0(y) + (a1 - b0(y)) * s) for s in S_] for y in (YP + .02, -11.6, yb + .02)]); p += feuille(B_, B_ + [c * (.4 if a0 else .6), 0, 0], "garniture_noire")          # dos parallele a la face : un dos plat traversait la plinthe droite, longue et cintree"""),
# ---- plancher
("""(g(-243.95), 243.95), (g(-241.5), 241.5), (13.55, 241.4), (14.60, 233.0),""", """(g(-243.95), 243.95), (g(-241.5), 241.5), (g(-239.4), 239.4), (13.8, 239.3), (14.60, 233.0),"""),
("""    \"\"\"plancher de cabine et du poste, echancre au droit de la porte ; marche et plancher sureleve de la soute\"\"\"""", """    \"\"\"plancher de cabine et du poste, echancre au droit de la porte, jusque sous le bord roule de la moquette du seuil (a = -239,45) ; marche et plancher sureleve de la soute\"\"\""""),
# ---- soute : angles arriere
("""b = np.maximum(np.where(P[:, 0] > .5, ipl(P[:, 1], F_SOUTE), np.where(P[:, 1] > 9.5, -242.3, ipl(P[:, 1], [(-1, -243.95), (2, a)]))) if a > -242 else a, ac_soute(P[:, 1]) + .15)""",
"""b = np.maximum(np.where(P[:, 0] > .5, ipl(P[:, 1], F_SOUTE), np.where(P[:, 1] > 9.5, -242.3, ipl(P[:, 1], [(-1, -243.95), (2, a)]))) if a > -242 else a, ac_soute(P[:, 1]) - .35)"""),
("""    A = (-241.1, -249.4, -253.7, -258.4, -263.5, -268.5, -273.0); n = len(T_SOUTE)""", """    A = (-241.1, -249.4, -253.7, -258.4, -263.5, -268.5, -273.6); n = len(T_SOUTE)"""),
("""    for x, y in zip(np.abs(B[o_, 0]) + .07, B[o_, 1]): L.append([(x * t, y, float(ac(y)) + .30) for t in np.linspace(-1, 1, 7)])                        # memes hauteurs que les sommets de la paroi : pas de jour dans l'angle""",
"""    for x, y in zip(np.abs(B[o_, 0]) + .15, B[o_, 1]): L.append([(x * t, y, float(ac(y)) + .30) for t in np.linspace(-1, 1, 7)])                        # memes hauteurs que les sommets de la paroi, qui passe derriere la cloison : pas de jour dans l'angle"""),
# ---- joint gauche du poste et de la cabine
("""    aj(arche() + couvre_joint(), "ARCHE",""", """    aj(arche() + couvre_joint() + fond_joint(), "ARCHE","""),
("""# -*- coding: utf-8 -*-
def etiquettes():""",
"""def fond_joint():
    \"\"\"bande sombre derriere le joint des garnitures du poste et de la cabine, a gauche ou aucun couvre-joint ne le cache : le joint de .06 in est noir, pas vert\"\"\"
    return _anneau([(A_JO - .55, -2.41), (A_JO + .55, -2.41), (A_JO + .55, -2.33), (A_JO - .55, -2.33)], G_, 9.4, 10.6, n=(7, 6), fin="garniture_noire")


def etiquettes():"""),
# ---- pare-soleil
("""w = np.cross(m, u); o = P.mean(0); q = X.bloc([((k - o) @ u, (k - o) @ w) for k in P], -.05, .05, .02, "verre_feu", bas=.02);""",
"""w = np.cross(m, u); o = P.mean(0); q = X.bloc(X.adouci([((k - o) @ u, (k - o) @ w) for k in P], [.45, .12, .15, .20, .15, .60, 2.2, 4.0, 6.0, 8.0, 6.0, 3.0, 1.6, .95], 11), -.05, .05, .02, "verre_feu", bas=.02);"""),
("""        t = X.balaye(np.array([(1.45, 29.44, -127.70), (11.5, 29.10, -128.55)]), .25, 10, "plastique_noir") + X.balaye(np.array([(11.25, 29.11, -128.52), (13.75, 29.02, -129.35)]), .42, 12, "plastique_noir") + X.balaye(np.array([(c[0], 28.62, c[2]), c + [0, .02, 0]]), .38, 12, "plastique_noir")""",
"""        t = X.balaye(np.array([(1.45, 29.44, -127.70), (11.5, 29.10, -128.55)]), .25, 18, "plastique_noir") + X.balaye(np.array([(11.25, 29.11, -128.52), (13.75, 29.02, -129.35)]), .42, 24, "plastique_noir") + X.balaye(np.array([(c[0], 28.62, c[2]), c + [0, .02, 0]]), .38, 22, "plastique_noir")"""),
("""(.37, .22), (.42, .12), (.42, 0)], 12, "rouge_vif").T(X.repere((10.28, 30.0, -127.75)""", """(.37, .22), (.42, .12), (.42, 0)], 20, "rouge_vif").T(X.repere((10.28, 30.0, -127.75)"""),
# ---- niches de l'eclairage de secours
("""K_ = [np.array(X.rentre(NICHE, d)) + o if d else np.array(NICHE) + o for d in (0, .05, .17, .24)]""", """N_ = coins_coupes(NICHE); K_ = [np.array(X.rentre(N_, d)) + o if d else N_ + o for d in (0, .05, .17, .24)]"""),
# ---- cote droit : fond du creux du coude, retour derriere le revetement
("""p += feuille(G, G - [.5, 0, 0], "garniture_noire"); R = []
""",
"""p += feuille(G, G - [.5, 0, 0], "garniture_noire"); R = []
    G = np.array([[(-_peau_x(v, a, -1, -2.7) - .02, v, a) for a in (-132.3, -136.0, -139.6, -143.2)] for v in (-2.0, 1.7)]); p += feuille(G, G - [.4, 0, 0], "garniture_noire")          # sous l'accoudoir, derriere l'extincteur : le fond du creux s'arretait trop haut
    G = np.array([[(x_lam(v) - .25, v, -146.94), (-_peau_x(v, -147.0, -1, -2.38), v, -146.98), (-_peau_x(v, -149.0, -1, -2.38), v, -149.0), (-_peau_x(v, -151.2, -1, -2.38), v, -151.2)] for v in (YP + .02, -12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0)]); p += feuille(G, G + [-.15, 0, .15], "garniture_noire")          # retour contre la peau, puis fond du joint jusque derriere le mur de la cabine
"""),
# ---- cotes du poste
("""    A = np.array([-111.0, -113.35]); L = [np.array([[(_peau_x(v, a, 1, -2.7), v, a) for a in A] for v in (YP + .3, -7, -1, 3.5)]""",
"""    A = np.array([-95.3, -99.0, -104.0, -108.0, -111.0, -113.35]); L = [np.array([[(_peau_x(v, a, 1, -2.7), v, a) for a in A] for v in (YP - .1, -11, -7, -1, 3.5)]"""),
("""    for G in L: p += feuille(G, G + [.5, 0, 0], "garniture_noire")
    return p""",
"""    L.append(np.array([[(_peau_x(v, a, 1, -1.9), v, a) for a in (-146.55, -148.3, -151.2)] for v in (YP + .3, -11, -7, -2, 3, 7, 10, 13.2)]))          # fond, entre ce panneau, l'encadrement de la porte pilote et la garniture claire
    for G in L: p += feuille(G, G + [.5, 0, 0], "garniture_noire")
    return p"""),
# ---- bouches d'air, plafonniers, projecteurs
("""def bouche_air(M, r, n=14, anneau="alu_brosse"):""", """def bouche_air(M, r, n=26, anneau="alu_brosse"):"""),
("""(.38, r * .33), (.38, r * .27), (.15, r * .25), (.15, 0)], 10, "anodise_gris",""", """(.38, r * .33), (.38, r * .27), (.15, r * .25), (.15, 0)], 16, "anodise_gris","""),
("""((p_plaf(s * 6.9, -166.0, 1.6), 1.6, 18, "acces"),""", """((p_plaf(s * 6.9, -166.0, 1.6), 1.6, 32, "acces"),"""),
("""(0, 0, 1)), 1.35, 13, "soute")):""", """(0, 0, 1)), 1.35, 26, "soute")):"""),
("""(.17, 1.44), (.11, 1.31), (.03, 1.26), (.03, 0)], 14, "chrome",""", """(.17, 1.44), (.11, 1.31), (.03, 1.26), (.03, 0)], 32, "chrome","""),
("""(.32, .50), (.24, .46), (.24, 0)], 12, "noir_satin").T(M); l += revolution([(.20, 0), (.20, .48), (.27, .43), (.30, 0)], 9, "eclairage").T(M)""", """(.32, .50), (.24, .46), (.24, 0)], 24, "noir_satin").T(M); l += revolution([(.20, 0), (.20, .48), (.27, .43), (.30, 0)], 18, "eclairage").T(M)"""),
# ---- masques de l'equipage
("""w = [2 * math.pi * k / 10 for k in range(10)]; tour = lambda""", """w = [2 * math.pi * k / 30 for k in range(30)]; tour = lambda"""),
("""    q = tige(-.06, .7, .95, 10, "noir_satin", .05).T(O) + nappe(np.array([tour(r, z, k, dx) for r, z, k, dx in ((1.35, .35, 1.0, 0), (2.05, .75, 1.0, 0), (2.28, 1.6, .98, .05), (2.20, 2.5, .95, .15), (1.75, 3.3, .90, .30), (1.10, 3.75, .85, .45))]), "caoutchouc_noir", bombe=.12).T(O)""",
"""    q = tige(-.06, .7, .95, 26, "noir_satin", .05).T(O) + nappe(np.array([tour(r, z, k, dx) for r, z, k, dx in lisse_ligne([(1.35, .35, 1.0, 0), (2.05, .75, 1.0, 0), (2.28, 1.6, .98, .05), (2.20, 2.5, .95, .15), (1.75, 3.3, .90, .30), (1.10, 3.75, .85, .45)], 2)]), "caoutchouc_noir", bombe=.12).T(O)"""),
("""q += X.balaye(np.array([(-.15 - d, 1.45 - d * .15, .45), (-.55 - d, 2.22 - d * .35, 1.35), (-.65 - d, 2.20 - d * .42, 2.45), (-.45 - d, 1.55 - d * .3, 3.35), (-.2 - d * .8, .7, 3.80)]), .30, 6, "gaine_noire").T(O)""",
"""q += X.balaye(lisse_ligne([(-.15 - d, 1.45 - d * .15, .45), (-.55 - d, 2.22 - d * .35, 1.35), (-.65 - d, 2.20 - d * .42, 2.45), (-.45 - d, 1.55 - d * .3, 3.35), (-.2 - d * .8, .7, 3.80)], 4), .30, 14, "gaine_noire").T(O)"""),
("""q += X.bloc(rc(l, h, .2), -.20, .22, .08, "silicone_rouge", bas=.08).T(O @ tra(x, y, z)""", """q += X.bloc(X.rect(l, h, .2, pas=18), -.20, .22, .08, "silicone_rouge", bas=.08).T(O @ tra(x, y, z)"""),
("""tige(-.1, .55, .13, 6, "alu_brosse", .03).T(O @ tra(-.35, .85, 3.95)""", """tige(-.1, .55, .13, 14, "alu_brosse", .03).T(O @ tra(-.35, .85, 3.95)"""),
("""[.45, .3, .3, .3], 45), f_toit, -.05, .18, "interieur_noir", .03) + X.balaye(np.array([(17.1, 30.5, -158.4), (17.25, 29.4, -157.9), (17.3, 28.0, -156.8), (17.4, 26.3, -155.6), (17.45, 25.1, -155.0), (17.3, 24.55, -154.75), (16.98, 24.55, -154.6), (16.85, 25.2, -154.45)]), .30, 7, "garniture_grise")""",
"""[.45, .3, .3, .3], 18), f_toit, -.05, .18, "interieur_noir", .03) + X.balaye(lisse_ligne([(17.1, 30.5, -158.4), (17.25, 29.4, -157.9), (17.3, 28.0, -156.8), (17.4, 26.3, -155.6), (17.45, 25.1, -155.0), (17.3, 24.55, -154.75), (16.98, 24.55, -154.6), (16.85, 25.2, -154.45)], 3), .30, 14, "garniture_grise")"""),
("""    q += X.balaye(np.array([(16.8, 30.65, -158.3), (16.25, 29.8, -157.3), (15.95, 28.8, -156.2), (16.0, 27.8, -155.2), (16.35, 27.0, -154.6), (16.8, 26.3, -154.3)]), .09, 5, "gaine_noire")""",
"""    q += X.balaye(lisse_ligne([(16.8, 30.65, -158.3), (16.25, 29.8, -157.3), (15.95, 28.8, -156.2), (16.0, 27.8, -155.2), (16.35, 27.0, -154.6), (16.8, 26.3, -154.3)], 3), .09, 8, "gaine_noire")"""),
("""q += X.bloc(rc(1.15, .8, .25), -1.55, 1.55, .12, "plastique_noir", bas=.12)""", """q += X.bloc(X.rect(1.15, .8, .25, pas=18), -1.55, 1.55, .12, "plastique_noir", bas=.12)"""),
("""tige(0, 1.5, .24, 6, "noir_satin", .05).T(X.repere(np.array([16.75, 26.3, -154.2]) + u * 1.4""", """tige(0, 1.5, .24, 16, "noir_satin", .05).T(X.repere(np.array([16.75, 26.3, -154.2]) + u * 1.4"""),
])
