# -*- coding: utf-8 -*-
# corrections du lot, partie 3 : baie de la prise de parc hors du radiateur d'huile, papillon de purge, calculateur du moteur
from modif1 import rempl
rempl("cotes_fuselage.py",[
("# charniere a piano en haut ; 108 a 124 deg selon les photos [R]","# charniere a piano en haut : l'axe est celui de la broche (mouv_fus_coffre.NOEUD) [M] ; ouverture 108 a 124 deg selon les photos [R]"),
])
rempl("trous_fus_coffre.py",[
("""MAISON = [(12.40, -87.46), (14.62, -87.44), (15.72, -87.97), (15.95, -88.12), (15.95, -88.40), (15.72, -88.66), (14.66, -89.38), (12.40, -89.40)]""",
"""MAISON = [(12.20, -87.83), (14.42, -87.81), (15.52, -88.34), (15.75, -88.49), (15.75, -88.77), (15.52, -89.03), (14.46, -89.75), (12.20, -89.77)]"""),
("""recale en x sur l'anneau de purge
""","""recale en x sur l'anneau de purge, en a sur le poussoir noir, 2,65 po derriere le papillon (F-HAHF 2,6 et 2,7 ; LVYd 2,6)
"""),
])
rempl("pieces_fus_coffre.py",[
("""BAIE = [(18.6, -15.2), (14.25, -19.4), (14.5, -22.3)]                      # coins interieurs de la baie (x, y) [E]""",
"""BAIE = [(18.6, -15.2), (15.20, -18.7), (15.20, -22.1)]; EP_BAIE = .05      # coins interieurs de la baie (x, y) et tole [E] ; a x 15,20 elle passe entre l'embase de la prise (x 15,27) et les deux bras du radiateur d'huile (x 15,10 au plus), qu'elle traversait"""),
("""p += nappe(G0, G0 + .07 * np.c_[m, np.zeros(len(m))][:, None], "gris_boitier")
    for a, da in ((a0, .07), (a1, -.07)):""","""p += nappe(G0, G0 + EP_BAIE * np.c_[m, np.zeros(len(m))][:, None], "gris_boitier")
    for a, da in ((a0, EP_BAIE), (a1, -EP_BAIE)):"""),
("""    c = TC.ventre([(15.42, -88.26)]); R = T.reperes(k, k.de_points(c), 0.0, (0, 1))[0]; s = [(.33, .06), (.33, .15), (.13, .33), (.115, .46), (.29, .60), (.355, .71), (.34, .82), (.24, .87), (.12, .80), (0, .71)];""",
"""    c = TC.ventre([(15.22, -88.80)]); R = T.reperes(k, k.de_points(c), 0.0, (0, 1))[0]; s = [(.33, .05), (.33, .10), (.13, .17), (.115, .22), (.29, .29), (.355, .35), (.345, .41), (.25, .45), (.12, .42), (0, .37)]      # haut de .45 : la photo le double de son reflet sur la porte polie (F-HAHF, N330KT, LVYd) [M]
    s ="""),
("""s = s + [(-x, z) for x, z in s[-2::-1]]
    p = tige(-.03, .085, .31, 20,""","""s + [(-x, z) for x, z in s[-2::-1]]
    p = tige(-.03, .065, .31, 20,"""),
("""# ================================================================== 8. prise de parc : sur le capot, flanc gauche bas""",
"""# ================================================================== 7 bis. calculateur du moteur, sur la paroi droite
CAL = (X_DROITE - .01, -82.70); X_E, Y_E = -1.55, 2.0                             # plan de la garniture (x) et milieu (a) de la platine ; centre du calculateur sur elle
H_CAL = lambda x, y, z: np.array([CAL[0] + z, y, CAL[1] - x])                     # repere de la platine (x vers l'arriere, y vers le haut, z vers la porte) -> H
Y_FX = -5.35; PASSE = (-9.8, -10.6)                                               # hauteur des faisceaux sous le calculateur ; traversee de la cloison avant (x, y), en face de la prise du faisceau moteur


def fiche(r):
    \"\"\"connecteur rond enfiche : embase, bague striee, raccord arriere ; axe Z, depuis la paroi (z = 0) jusqu'a la sortie du cable (z = 1,9).\"\"\"
    return revolution([(-.03, 0), (-.03, r + .13), (.09, r + .13), (.09, r - .02), (.28, r - .02), (.31, r + .07), (.86, r + .07), (.90, r - .01), (1.36, r - .06), (1.52, r * .66), (1.90, r * .66), (1.90, 0)], 14, seuil=40, fins=["noir_satin"] * 4 + ["nickel"] * 3 + ["noir_satin"] * 4)


def collier(P, i, r, pied, n):
    \"\"\"collier double de caoutchouc sur le cable P au point i, avec sa patte vissee : pied = point du support, n = sa normale.\"\"\"
    c, u = np.asarray(P[i], float), B.norme(np.asarray(P[i + 1], float) - np.asarray(P[i - 1], float)); pied, n = np.asarray(pied, float), np.asarray(n, float); h = float((c - pied) @ n); w = B.norme(np.cross(n, u)); M = repere(c, u, w)
    return revolution([(-.20, r - .02), (-.20, r + .05), (-.17, r + .07), (.17, r + .07), (.20, r + .05), (.20, r - .02)], 14, "caoutchouc_noir", ferme=True).T(M) + bloc(rect(.36, r + .62, .06, 0, -(r + .62) / 2, 45), 0, .06, .015, "alu_brut").T(repere(c - (h - .01) * n, n, u)) + tige(.04, .16, .13, 8, "visserie", .02).T(repere(c - (h - .01) * n - (r + .36) * np.cross(n, u), n, u))


def calculateur():
    \"\"\"calculateur du moteur (FADEC) et boitier de transmission de ses donnees (DCTU). Le manuel (7.6.4) les met dans le coffre avant, relies au faisceau du moteur ; aucune photo ne les montre : sur LVY1 la paroi droite est dans le noir et rien n'y brille, d'ou des boitiers sombres. Formes, tailles et cablage : [E].\"\"\"
    M = np.eye(4); M[:3, 0], M[:3, 2], M[:3, 3] = (0, 0, -1), (1, 0, 0), H_CAL(0, 0, 0); n, v = "noir_satin", "visserie"; L = []
    p = bloc(rect(12.6, 13.6, .6, 0, -.3, 45), 0, .13, .03, "noir_mat") + somme([tige(.11, .25, .17, 8, v, .03).T(tra(x, y, 0)) for x in (-5.95, 5.95) for y in (-6.75, -2.4, 1.9, 6.15)])
    # calculateur : quatre pattes sur plots elastiques, corps, levre du joint, couvercle a ailettes, vis du pourtour
    for x in (-4.22, 4.22):
        for y in (-3.05, 3.05): p += (revolution([(.11, 0), (.11, .42), (.20, .50), (.32, .42), (.44, .50), (.56, .42), (.56, 0)], 12, "caoutchouc_noir", seuil=60) + bloc(rect(1.15, 1.05, .30, 0, 0, 45), .55, .80, .04, n) + tige(.78, .98, .21, 8, v, .03) + tige(.96, 1.10, .09, 8, v, .02)).T(tra(X_E + x, Y_E + y, 0))
    p += bloc(rect(7.6, 8.4, .35, X_E, Y_E, 30), .50, 2.45, .06, n, bas=.05) + bloc(rect(7.94, 8.74, .42, X_E, Y_E, 30), 2.42, 2.64, .03, n, bas=.03) + bloc(rect(7.44, 8.24, .3, X_E, Y_E, 30), 2.60, 3.45, .10, n)
    p += somme([tige(2.62, 2.73, .085, 8, v, .02).T(tra(X_E + x, Y_E + y, 0)) for x, y in [(s * 3.85, t) for s in (-1, 1) for t in (-3.5, -1.2, 1.2, 3.5)] + [(t, s * 4.25) for s in (-1, 1) for t in (-2.4, 0, 2.4)]])
    p += somme([bloc([(x - .07, Y_E - 3.7), (x + .07, Y_E - 3.7), (x + .07, Y_E + 1.9), (x - .07, Y_E + 1.9)], 3.40, 3.98, .035, n) for x in X_E + np.linspace(-3.08, 3.08, 9)])
    F5 = [(X_E - 2.85, .50), (X_E - 1.35, .50), (X_E - .08, .36), (X_E + 1.20, .50), (X_E + 2.72, .50)]; p += somme([fiche(r).T(repere((x, Y_E - 4.2, 1.45), (0, -1, 0), (1, 0, 0))) for x, r in F5])
    L.append(d_(p.T(M), "SOUTE_CALCULATEUR", FU, "Calculateur du moteur (FADEC, voies A et B) sur sa platine, contre la paroi droite du coffre", "[O] dans le coffre avant, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.7))
    # boitier de donnees, ses deux pattes et ses deux fiches
    x, y = 4.75, 3.2; p = bloc(rect(2.7, 4.4, .22, x, y, 45), .12, 1.20, .05, "gris_boitier") + bloc(rect(2.7, 4.4, .22, x, y, 45), 1.22, 1.62, .07, "gris_boitier", bas=.02) + bloc(rect(1.5, 5.5, .2, x, y, 45), .12, .22, .02, "gris_boitier") + somme([tige(.20, .33, .13, 8, v, .02).T(tra(x + s, y + t, 0)) for s in (-.42, .42) for t in (-2.5, 2.5)] + [tige(1.60, 1.68, .08, 8, v, .02).T(tra(x + s, y + t, 0)) for s in (-1.1, 1.1) for t in (-1.95, 1.95)]) + somme([fiche(.30).T(repere((x + s, y - 2.2, .90), (0, -1, 0), (1, 0, 0))) for s in (-.62, .62)])
    L.append(d_(p.T(M), "SOUTE_DCTU", FU, "Boîtier de collecte et de transmission des données du moteur (DCTU), à côté du calculateur", "[O] dans le coffre avant, relié au FADEC, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.7))
    # faisceaux : vers le moteur par la cloison avant, vers la cabine par la paroi arriere
    ga, no = "gaine_noire", "caoutchouc_noir"; X0, Y0 = PASSE; S_ = [H_CAL(X_E + .10, Y_FX + .10, 1.36), H_CAL(X_E - 1.4, Y_FX, 1.36), H_CAL(X_E - 2.9, Y_FX - .08, 1.40), (-18.45, -6.0, -77.55), (-17.55, -6.85, -76.82), (-15.8, -8.05, -76.56), (-14.0, -9.15, -76.58), (-12.4, -9.98, -77.00), (-11.1, -10.42, -77.95), (-10.25, -10.58, -78.55), (X0, Y0, -78.25), (X0, Y0, A_AV - 1.80)]
    P = np.array(souple(S_, .8)); p = balaye(P, .40, 12, ga); ar = float(a_arriere(Y_FX)); Q = np.array(souple([H_CAL(X_E + 1.0, Y_FX + .12, 1.36), H_CAL(X_E + 2.4, Y_FX, 1.36), H_CAL(3.0, Y_FX, 1.30), H_CAL(5.6, Y_FX, 1.30), (CAL[0] + 1.30, Y_FX, ar - .05)], .8)); q = balaye(Q, .30, 10, ga); p += q
    for (x, r), s in zip(F5, (-1, -1, -1, 1, 1)): p += cable([H_CAL(x, Y_E - 6.02, 1.45), H_CAL(x, Y_E - 6.45, 1.45), H_CAL(x + s * .28, Y_FX + .42, 1.42), H_CAL(x + s * .95, Y_FX + .10, 1.38), H_CAL(x + s * 1.6, Y_FX, 1.36)], r * .60, 8, ga, .5)
    for s in (-.62, .62): p += cable([H_CAL(4.75 + s, -.82, .90), H_CAL(4.75 + s, -2.2, .84), H_CAL(4.6 + .8 * s, -3.9, .95), H_CAL(4.2 + s * .6, -4.95, 1.22), H_CAL(3.4 + s * .6, Y_FX, 1.30)], .17, 8, ga, .8)
    p += fiche(.50).T(repere((X0, Y0, A_AV), (0, 0, -1), (0, 1, 0))) + revolution([(-.02, .28), (-.02, .62), (.05, .66), (.16, .60), (.20, .44), (.20, .28)], 16, no, ferme=True).T(repere((CAL[0] + 1.30, Y_FX, ar), (0, 0, 1), (0, 1, 0)))
    i = lambda T_, a: int(np.argmin(np.abs(T_[:, 2] - a))); j = int(np.argmin(np.abs(P[:, 0] + 15.0))); p += collier(P, i(P, -79.4), .40, H_CAL(0, 0, .13), (1, 0, 0)) + collier(Q, i(Q, -87.2), .30, H_CAL(0, 0, .13), (1, 0, 0)) + collier(P, j, .40, (0, 0, A_AV), (0, 0, -1))
    L.append(d_(p, "SOUTE_CALCULATEUR_FAISCEAU", FU, "Faisceaux du calculateur : vers le moteur à travers la cloison avant, vers la cabine par la paroi arrière", "[O] liaison au faisceau du moteur, manuel 7.6.4 ; [E] tracé, colliers", (-6, -3, 0), densite=.6)); return L


# ================================================================== 8. prise de parc : sur le capot, flanc gauche bas"""),
("""    pose("coffret_creme", "SOUTE_COFFRET_CREME",""",
"""    pose("calculateur", "SOUTE_CALCULATEUR", H_CAL(X_E, Y_E + 3.03, 3.45), (1, 0, 0), (0, 0, -1), "Plaque du calculateur : FADEC, voies A et B", "[O] noms donnés par le manuel ; [E] plaque")
    pose("coffret_creme", "SOUTE_COFFRET_CREME","""),
("""housses() + verrou() + trappe()""","""housses() + verrou() + calculateur() + trappe()"""),
])
rempl("dessins_fus_coffre.py",[
("""coffret_creme=(2.10, .48))""","""coffret_creme=(2.10, .48), calculateur=(3.20, 1.10))"""),
("""

if __name__ == "__main__":""","""
    # ---- plaque du calculateur : les seuls mots sont ceux du manuel (FADEC, CH.A et CH.B des disjoncteurs) ; aucune photo ne la montre
    t = Toile("calculateur"); t.cadre(-1.60, -.55, 1.60, .55, .08, fond=noir); t.cadre(-1.54, -.49, 1.54, .49, .05, coul=clair, ep=.018); t.texte(0, .16, "FADEC", police(B, .30), blanc, "m", 1.62); t.barre(-1.38, 1.38, -.12, .014, clair); f = police(A, .13)
    for x, s_ in ((-.74, "CH. A"), (.74, "CH. B")): t.texte(x, -.30, s_, f, blanc)
    t.garde()


if __name__ == "__main__":"""),
])
