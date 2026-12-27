# -*- coding: utf-8 -*-
# calculateur allege (budget de triangles du module), quelques rondeurs cachees allegees
import io, re
from modif1 import rempl, S
f=S+"pieces_fus_coffre.py"; t=io.open(f,encoding="utf8",newline="").read()
a=t.index("def fiche(r):"); b=t.index("# ================================================================== 8. prise de parc : sur le capot, flanc gauche bas")
neuf='''VIS6 = lambda r, z0, z1: extrusion(cercle(0, 0, r, 6), z0, z1, fin="visserie")      # tete de vis six pans, vue de loin


def fiche(r, n=10):
    """connecteur rond enfiche : embase, bague, raccord arriere ; axe Z, depuis la paroi (z = 0) jusqu'a la sortie du cable (z = 1,9)."""
    return revolution([(-.03, 0), (-.03, r + .12), (.10, r + .12), (.12, r + .05), (.86, r + .05), (.92, r - .05), (1.36, r - .06), (1.55, r * .66), (1.90, r * .66), (1.90, 0)], n, seuil=40, fins=["noir_satin"] * 3 + ["nickel"] * 2 + ["noir_satin"] * 4)


def collier(P, i, r, h, n):
    """collier de caoutchouc sur le cable P au point i, tenu par une patte vissee a la distance h du cable ; n = normale du support."""
    c, u = np.asarray(P[i], float), B.norme(np.asarray(P[i + 1], float) - np.asarray(P[i - 1], float)); n = np.asarray(n, float); w = np.cross(n, u)
    return revolution([(-.20, r - .02), (-.20, r + .06), (.20, r + .06), (.20, r - .02)], 10, "caoutchouc_noir", ferme=True).T(repere(c, u, w)) + bloc([(-.19, -r - .62), (.19, -r - .62), (.19, 0), (-.19, 0)], 0, .06, .015, "alu_brut").T(repere(c - (h + .01) * n, n, u)) + VIS6(.13, .04, .16).T(repere(c - (h + .01) * n - (r + .36) * np.cross(n, u), n, u))


def calculateur():
    """calculateur du moteur (FADEC) et boitier de transmission de ses donnees (DCTU). Le manuel (7.6.4) les met dans le coffre avant, relies au faisceau du moteur ; aucune photo ne les montre : sur LVY1 la paroi droite est dans le noir et rien n'y brille, d'ou des boitiers sombres. Formes, tailles et cablage : [E]."""
    M = np.eye(4); M[:3, 0], M[:3, 2], M[:3, 3] = (0, 0, -1), (1, 0, 0), H_CAL(0, 0, 0); n = "noir_satin"; L = []; r4 = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    p = bloc(rect(12.6, 13.6, .6, 0, -.3, 45), 0, .13, .03, "noir_mat") + somme([VIS6(.17, .10, .25).T(tra(x, y, 0)) for x in (-5.95, 5.95) for y in (-6.75, -.3, 6.15)])
    # calculateur : quatre pattes sur plots elastiques, corps, levre du joint, couvercle a ailettes, vis du pourtour
    pied = revolution([(.11, 0), (.11, .57), (.50, .57), (.50, 0)], 10, "caoutchouc_noir") + bloc(r4(-.56, .56, -.52, .52), .55, .80, .04, n) + VIS6(.24, .78, .98) + VIS6(.09, .97, 1.10); p += somme([pied.T(tra(X_E + x, Y_E + y, 0)) for x in (-4.22, 4.22) for y in (-3.05, 3.05)])
    p += bloc(rect(7.6, 8.4, .35, X_E, Y_E, 45), .50, 2.45, .06, n) + bloc(rect(7.94, 8.74, .42, X_E, Y_E, 45), 2.42, 2.64, .03, n) + bloc(rect(7.44, 8.24, .3, X_E, Y_E, 45), 2.60, 3.45, .10, n)
    p += somme([VIS6(.085, 2.62, 2.73).T(tra(X_E + x, Y_E + y, 0)) for x, y in [(s * 3.85, t) for s in (-1, 1) for t in (-3.4, 0, 3.4)] + [(t, s * 4.25) for s in (-1, 1) for t in (-2.2, 2.2)]])
    p += somme([bloc(r4(x - .07, x + .07, Y_E - 3.7, Y_E + 1.9), 3.40, 3.98, .035, n) for x in X_E + np.linspace(-3.0, 3.0, 7)])
    F3 = [(X_E - 2.55, .56, -1), (X_E - .75, .56, -1), (X_E + 2.3, .50, 1)]; p += somme([fiche(r).T(repere((x, Y_E - 4.2, 1.45), (0, -1, 0), (1, 0, 0))) for x, r, _ in F3])
    L.append(d_(p.T(M), "SOUTE_CALCULATEUR", FU, "Calculateur du moteur (FADEC, voies A et B) sur sa platine, contre la paroi droite du coffre", "[O] dans le coffre avant, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.7))
    # boitier de donnees et sa fiche
    x, y = 4.75, 3.2; p = bloc(rect(2.7, 4.4, .22, x, y, 45), .12, 1.20, .05, "gris_boitier") + bloc(rect(2.7, 4.4, .22, x, y, 45), 1.22, 1.62, .07, "gris_boitier") + bloc(r4(x - .8, x + .8, y - 2.75, y + 2.75), .12, .22, .02, "gris_boitier") + somme([VIS6(.13, .20, .33).T(tra(x + s, y + t, 0)) for s in (-.45, .45) for t in (-2.5, 2.5)]) + fiche(.32, 8).T(repere((x, y - 2.2, .90), (0, -1, 0), (1, 0, 0)))
    L.append(d_(p.T(M), "SOUTE_DCTU", FU, "Boîtier de collecte et de transmission des données du moteur (DCTU), à côté du calculateur", "[O] dans le coffre avant, relié au FADEC, manuel 7.6.4 ; [E] forme, taille et place exacte", (-6, 0, 0), densite=.7))
    # faisceaux : vers le moteur par la cloison avant, vers la cabine par la paroi arriere
    ga = "gaine_noire"; X0, Y0 = PASSE; ar = float(a_arriere(Y_FX)); P = np.array(souple([H_CAL(X_E + .4, Y_FX + .06, 1.36), H_CAL(X_E - 1.9, Y_FX, 1.38), H_CAL(X_E - 3.3, Y_FX - .22, 1.50), (-17.75, -6.6, -76.95), (-15.6, -8.1, -76.56), (-13.2, -9.6, -76.70), (-11.4, -10.38, -77.75), (-10.3, -10.58, -78.50), (X0, Y0, -78.15), (X0, Y0, A_AV - 1.80)], 1.5)); p = balaye(P, .40, 10, ga)
    Q = np.array(souple([H_CAL(X_E + 1.2, Y_FX + .06, 1.36), H_CAL(X_E + 3.4, Y_FX, 1.34), H_CAL(5.0, Y_FX, 1.30), (CAL[0] + 1.30, Y_FX, ar - .05)], 1.6)); p += balaye(Q, .30, 8, ga)
    for x, r, s in F3: p += cable([H_CAL(x, Y_E - 6.02, 1.45), H_CAL(x, Y_E - 6.45, 1.45), H_CAL(x + s * .30, Y_FX + .40, 1.42), H_CAL(x + s * .95, Y_FX + .08, 1.38), H_CAL(x + s * 1.7, Y_FX - .02, 1.36)], r * .60, 8, ga, 1.2)
    p += cable([H_CAL(4.75, -.82, .90), H_CAL(4.72, -2.4, .86), H_CAL(4.45, -4.1, 1.0), H_CAL(4.05, -5.0, 1.24), H_CAL(3.3, Y_FX, 1.32)], .18, 6, ga, 1.8)
    p += fiche(.50, 12).T(repere((X0, Y0, A_AV), (0, 0, -1), (0, 1, 0))) + revolution([(-.02, .28), (-.02, .64), (.12, .62), (.18, .28)], 12, "caoutchouc_noir", ferme=True).T(repere((CAL[0] + 1.30, Y_FX, ar), (0, 0, 1), (0, 1, 0)))
    j = lambda T_, k, v: int(np.argmin(np.abs(T_[:, k] - v))); i, k = j(P, 0, -14.6), j(Q, 2, -86.6); p += collier(P, i, .40, A_AV - P[i, 2], (0, 0, -1)) + collier(Q, k, .30, Q[k, 0] - CAL[0] - .13, (1, 0, 0))
    L.append(d_(p, "SOUTE_CALCULATEUR_FAISCEAU", FU, "Faisceaux du calculateur : vers le moteur à travers la cloison avant, vers la cabine par la paroi arrière", "[O] liaison au faisceau du moteur, manuel 7.6.4 ; [E] tracé, colliers", (-6, -3, 0), densite=.6)); return L


'''
t=t[:a]+neuf+t[b:]; io.open(f,"w",encoding="utf8",newline="").write(t)
rempl("pieces_fus_coffre.py",[
# charniere : douze pans suffisent, elle affleure
("(l, rn - .005), (l, 0)], 18, \"fuselage_ext\")","(l, rn - .005), (l, 0)], 12, \"fuselage_ext\")"),
("p += balaye(P, rn - .012, 12, \"fuselage_ext\")","p += balaye(P, rn - .012, 8, \"fuselage_ext\")"),
("p += tige(-.02, .035, .034, 8, \"acier_nu\", .008)","p += tige(-.02, .035, .034, 6, \"acier_nu\", .008)"),
# cadre : un point de moins sur le dos cache
("-.515, -.515, -.515, -.50, -.445, -.445, -.445, -.36, -.10, .85]","-.515, -.515, -.515, -.50, -.445, -.445, -.445, -.10, .85]"),
("[-.71, -.93, -.97, -1.0, -1.0, -.93, -.71, -.42, -.19, -.122]","[-.71, -.93, -.97, -1.0, -1.0, -.93, -.71, -.19, -.122]"),
('["cadre_porte_gris"] * 10 + ["primaire_vert"] * 6 ','["cadre_porte_gris"] * 10 + ["primaire_vert"] * 5 '),
("an = G.tore(0, .47, .075, 16, 6, \"inox\")","an = G.tore(0, .47, .075, 14, 5, \"inox\")"),
])
