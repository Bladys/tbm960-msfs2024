# -*- coding: utf-8 -*-
# corrections du lot, partie 2 : charniere a piano, trou de la peau, lame, axe de la porte, fond des joints
from modif1 import rempl
rempl("mouv_fus_coffre.py",[
("""def axe_ideal():
    \"\"\"axe de charniere que demandent la peau et le contour de la porte : milieu de la baguette, a .205 au-dessus du joint, .10 sous la surface. Sert a controler F.AXES.\"\"\"
    C = T.serre(CS, .4, .4); W = T._dehors(C, True); m = W[:, 0] > .97; Q = KS.point(C[m] + .205 * W[m], -.10);""",
"""NOEUD = (.135, -.103, .100)                                                      # charniere a piano, dans une section du bord haut de la porte : axe a .135 au-dessus du milieu du joint et .103 sous la peau, rayon .100 ; elle affleure entre le joint de la porte et le trait fin .24 plus haut (F-HAHF et N330KT : .24 a .26 d'un trait a l'autre) [M]


def axe_ideal():
    \"\"\"axe de charniere que demandent la peau et le contour de la porte : celui de la broche (NOEUD). Sert a controler F.AXES.\"\"\"
    C = T.serre(CS, .4, .4); W = T._dehors(C, True); m = W[:, 0] > .97; Q = KS.point(C[m] + NOEUD[0] * W[m], NOEUD[1]);"""),
])
rempl("trous_fus_coffre.py",[
("""\"\"\"Trous du module coffre dans la peau : la petite porte polie du panneau du filtre a carburant (ventre gauche) ; l'encoche ou se loge la charniere a piano, juste au-dessus de la porte (la ligne sombre visible au-dessus du joint sur F-HAHF et N330KT).\"\"\"""",
"""\"\"\"Trous du module coffre dans la peau : la petite porte polie du panneau du filtre a carburant (ventre gauche) ; le trou de la porte du coffre, agrandi en haut d'une encoche ou se loge la charniere a piano (le trait fin visible au-dessus du joint sur F-HAHF et N330KT).\"\"\""""),
("""import mouv_fus_coffre as K
import surface_fuselage as S

E0, E1, F0, F1 = .070, .352, .165, .848                                          # bords de l'encoche (pouces au-dessus du contour de la porte) ; etendue en fraction de la largeur haute de la porte, depuis l'avant [M]""",
"""import cotes_fuselage as F
import mouv_fus_coffre as K
import surface_fuselage as S

E1, F0, F1 = .255, .178, .853                                                    # bord haut de l'encoche (pouces au-dessus du contour de la porte), a .020 des noeuds ; etendue en fraction de la largeur haute de la porte, depuis l'avant : 10,5 po, releve sur F-HAHF (deux photos) et N330KT [M]"""),
("""def encoche():
    L, W = ligne(); return T.direct(np.r_[L + E0 * W, (L + E1 * W)[::-1]])""",
"""def trou_porte():
    \"\"\"(carte, contour) du trou de la peau pour la porte du coffre : F.trou("soute"), plus l'encoche de la charniere aux bouts en biais (F-HAHF, photo 651). La peau n'a pas de languette entre la porte et la charniere : la lame mobile y passe quand la porte s'ouvre.\"\"\"
    k, C = F.trou("soute"); D = T.serre(C, .4, .4); L, W = ligne(9); m = (D[:, 0] > L[:, 0].min() - .4) & (D[:, 1] < L[0, 1]) & (D[:, 1] > L[-1, 1]); i = int(np.nonzero(m & ~np.roll(m, 1))[0][0]); n = int(m.sum()); assert np.roll(m, -i)[:n].all()
    R = np.roll(D, -i, 0)[n:]; N = np.r_[L[:1] + F.JEU * W[:1], L + E1 * W, L[-1:] + F.JEU * W[-1:]]; N[1, 1] -= .13; N[-2, 1] += .13; N = N if abs(R[-1, 1] - N[0, 1]) < abs(R[-1, 1] - N[-1, 1]) else N[::-1]; return k, T.direct(np.r_[R, N])"""),
("""TROUS = [dict(nom="charniere_soute", theta0=95.0, contour=encoche().tolist()), dict(nom="porte_filtre",""",
"""TROUS = [dict(nom="porte_filtre","""),
])
rempl("pieces_fus_peau.py",[
("""def panneau_peau(nom, troncon, cote, maille=(1.4, 3.4), dos=True):""",
"""JEU_DROIT = .02                                                                  # demi-jeu du joint du panneau visse de droite : trait de .04 po, plus fin que ceux des portes (.033 a .055 sur N961PG et F-HAHF) [M]


def trou_de(nom):
    \"\"\"trou de la peau : celui de F.trou, sauf le panneau visse de droite (joint plus fin) et la porte du coffre (trou agrandi d'une encoche pour sa charniere a piano).\"\"\"
    if nom == "panneau_droit": return F.contour(nom, JEU_DROIT)
    if nom == "soute": import trous_fus_coffre as TC; return TC.trou_porte()
    return F.trou(nom)


def panneau_peau(nom, troncon, cote, maille=(1.4, 3.4), dos=True):"""),
("""        q, c = F.trou(n)
        if a1 <""","""        q, c = trou_de(n)
        if a1 <"""),
("""    X = np.load(os.path.join(ICI, "vis_panneau.npy")); k = T.Carte(-95); return T.seme(T.vis_fraisee(d, "vis_peinte"),""",
"""    X = np.load(os.path.join(ICI, "vis_panneau.npy")); k = T.Carte(-95); return T.seme(T.vis_fraisee(d, "acier_nu"),"""),
("""def bord_replie():""",
"""def feuillure_panneau_droit():
    \"\"\"cadre noir sous le joint du panneau visse de droite : le panneau s'y visse, et le joint montre un fond noir au lieu du compartiment.\"\"\"
    k, C = F.contour("panneau_droit"); return T.moulure(k, C, [(.42, -.072), (.42, -.112), (-.80, -.112), (-.80, -.072)], "joint_noir", bord=(1.4, 3.0))


def bord_replie():"""),
("""    k, C = F.panneau("panneau_droit"); o = T.tole(""","""    k, C = F.contour("panneau_droit", -JEU_DROIT); o = T.tole("""),
("""    d(bord_replie(), "PEAU_BORD_PUITS",""",
"""    d(feuillure_panneau_droit(), "PEAU_FEUILLURE_DROITE", "Cadre noir derrière le joint du panneau vissé de droite", "[P] fond noir du joint ; [E] largeur et profondeur", (-20, 0, 0), atlas="A", densite=.4, niv=3)
    d(bord_replie(), "PEAU_BORD_PUITS","""),
])
rempl("pieces_fus_coffre.py",[
("""COTE_E = [.85, .04, .032, -.012, -.03] + [""","""COTE_E = [.85, .15, .04, .032, -.012, -.03, -.05] + ["""),
("""COTE_D = [-.062, -.062, -.115, -.115, -.085] + [""","""COTE_D = [-.085, -.085, -.085, -.115, -.115, -.085, -.0855] + ["""),
("""fins = ["joint_noir"] * 3 + ["cadre_porte_gris"] * 11 + ["primaire_vert"] * 6
    p = anneau(sections(C, W, E, D), fins, True, [(i0, i1, 10, 15) for i0, i1 in rangs_gaches(C)]);""",
"""fins = ["cadre_porte_gris"] + ["joint_noir"] * 5 + ["cadre_porte_gris"] * 10 + ["primaire_vert"] * 6      # noir au fond du joint de la porte seulement ; gris sous le trait fin de la charniere et sur la levre
    p = anneau(sections(C, W, E, D), fins, True, [(i0, i1, 12, 17) for i0, i1 in rangs_gaches(C)]);"""),
("""    Q, X = TC.ligne(19, TC.F0 + .004, TC.F1 - .004); P = KS.point(Q + .211 * X, -.095); n = 9; p = Piece()
    for i in range(n):
        t0, t1 = i / n + .0022, (i + 1) / n - .0022; a, b = (np.array([np.interp(t, np.linspace(0, 1, len(P)), P[:, c]) for c in range(3)]) for t in (t0, t1)); l = float(np.linalg.norm(b - a)); p += revolution([(0, 0), (0, .108), (.018, .126), (l - .018, .126), (l, .108), (l, 0)], 14, "fuselage_ext").T(repere(a, b - a, (1, 0, 0)))
    p += balaye(P[[0, 5, 9, 13, 18]], .045, 8, "acier_nu"); L.append(d_(p, "SOUTE_CHARNIERE", FU, "Charnière à piano de la porte du coffre : neuf nœuds sur une broche, au ras de la peau", "[M] place et longueur ; [E] diamètre", (4, 3, 0)))""",
"""    n = 9; en, dn, rn = K.NOEUD; Q, X = TC.ligne(n + 1, TC.F0 + .009, TC.F1 - .009); P = KS.point(Q + en * X, dn); p = Piece()
    for a, b in zip(P, P[1:]): u = B.norme(b - a); l = float(np.linalg.norm(b - a)) - .010; p += revolution([(0, 0), (0, rn - .005), (.005, rn), (l - .005, rn), (l, rn - .005), (l, 0)], 18, "fuselage_ext").T(repere(a + .005 * u, u, (1, 0, 0)))      # noeuds presque jointifs, peints comme la peau : aucune separation visible sur les photos
    p += balaye(P, rn - .012, 12, "fuselage_ext")
    for a, u in ((P[0], P[0] - P[1]), (P[-1], P[-1] - P[-2])): p += tige(-.02, .035, .034, 8, "acier_nu", .008).T(repere(a, u, (1, 0, 0)))
    L.append(d_(p, "SOUTE_CHARNIERE", FU, "Charnière à piano de la porte du coffre : neuf nœuds sur une broche, au ras de la peau", "[M] place, longueur et largeur : F-HAHF, N330KT ; [E] nombre de nœuds", (4, 3, 0)))"""),
("""    r = lambda e, d: KS.point(Q + e * X, d); A = np.stack([r(e, d) for e, d in ((-.42, -.050), (-.02, -.050), (.010, -.022), (.105, -.022))], 1); N = np.stack([r(e, d) for e, d in ((-.42, -.074), (-.005, -.074), (.021, -.046), (.105, -.046))], 1); return nappe(A, N, "alu_brut")""",
"""    r = lambda e, d: KS.point(Q + e * X, d); A = np.stack([r(e, -.056) for e in (-.42, -.03, .11)], 1); N = np.stack([r(e, -.080) for e in (-.42, -.03, .11)], 1); return nappe(A, N, "joint_noir", "alu_brut", "joint_noir")      # face noire : c'est elle qu'on voit au fond du joint"""),
("""    \"\"\"lame de charniere : bande mince sous la tole de la porte, coudee dans le jeu pour rejoindre les noeuds au-dessus de la collerette du cadre.\"\"\"""",
"""    \"\"\"lame mobile de la charniere : bande mince et droite sous la tole de la porte, qui passe entre la peau et la collerette du cadre pour entrer dans les noeuds.\"\"\""""),
])
