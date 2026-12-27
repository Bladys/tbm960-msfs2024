# -*- coding: utf-8 -*-
import re, sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/"
# --- pieces_moyeu : le mecanisme interne disparait
t = open(S + "pieces_moyeu.py", encoding="utf-8").read().replace("\r\n", "\n")


def bloc_de(t, nom, avec=""):
    """texte d'une fonction de premier niveau, lignes vides finales comprises"""
    m = re.search(r"(?ms)^def %s\(.*?(?=^(?:def |# -{10,})|\Z)" % nom, t); return m.group(0)


L = [(bloc_de(t, n), "") for n in ("piston", "ecrou_piston", "coupelle", "ressort_drapeau", "fourche", "plaque_510", "tiges_guides")]
L += [('"""Moyeu 295, cylindre 40, piston, fourche, systeme beta, cloison arriere.', '"""Moyeu 295, cylindre 40, tige de pas, systeme beta, cloison arriere, degivrage. Le mecanisme enferme dans le moyeu (piston, fourche, ressort, roulements) a ete retire : rien ne le montrait.'),
      ('from formes import balaye, souple, bloc, rect\n', 'from formes import balaye, souple, bloc, rect, repere, ecrou, bombee\n'),
      ('    """Vis 90/95, bague 43, circlip 41, plaque de butee 60, plaque anti-rotation 50, vis 70/80."""', '    """Vis 90/95, plaque de butee 60, plaque anti-rotation 50, vis 70/80."""'),
      ('    bague = tube(7.72, 8.36, C.TIGE[2] + .015, 1.00, 32, "bronze", .04) + tube(8.37, 8.42, .84, 1.06, 28, "acier")\n', ''),
      ('    return vis, bague, butee, p50, v50', '    return vis, butee, p50, v50')]
v = bloc_de(t, "faisceaux_degivrage")
n = '''def faisceaux_degivrage():
    """Par pale : collier a vis tangente sur coussinet de caoutchouc autour du pied, gaine tressee avec du mou, manchon thermoretractable, trois fils a cosse, barrette a bornes et bride de gaine sur la face avant de la cloison [E].
    Pose de repos ; dans le repere local, x = tangente, y = vers le nez, z = rayon. La gaine suit la pale par un bout et la cloison par l'autre."""
    b = C.BETA_MILIEU * RAD; R = C.R_BARRETTE; noir = "caoutchouc"; dec = tra(.058 * math.cos(b), .058 * math.sin(b))                # le pied de pale est rond a cet endroit, decale de .058 in
    p = revolution([(7.45, 1.46), (7.45, 1.52), (7.47, 1.535), (7.79, 1.535), (7.81, 1.52), (7.81, 1.46)], 32, noir).T(dec)              # coussinet qui deborde du feuillard
    p = p + revolution([(7.53, 1.53), (7.535, 1.560), (7.725, 1.560), (7.73, 1.53)], 32, "acier_poli", seuil=20).T(dec)                  # feuillard
    a = -140 * RAD; er = np.array([math.cos(a), math.sin(a), 0]); et = np.array([-er[1], er[0], 0]); V = np.eye(4); V[:3, 0], V[:3, 1], V[:3, 2] = et, (0, 0, 1), er; V[:3, 3] = er * 1.55 + np.array([.058 * math.cos(b), .058 * math.sin(b), 7.63])
    V[:3, 1] = np.cross(V[:3, 2], V[:3, 0])                                                                                        # boitier de la vis tangente : vers l'arriere quand la pale est en drapeau, donc au parking, dans la grande ouverture de la decoupe
    p = p + bloc(rect(.34, .27, .05, pas=45), 0, .20, .035, "acier_poli").T(V) + bloc(rect(.62, .20, .03, pas=45), 0, .045, .015, "acier_poli").T(V)
    vis = revolution([(-.30, 0), (-.30, .062), (-.18, .075), (.17, .075)], 10, "acier") + six_pans(.21, .12, fin="acier", z0=.17) + extrusion(rect(.026, .16), .285, .2905, fin=noir)
    p = p + vis.T(V @ tra(0, 0, .115) @ rot("Y", 90))
    p = p + bloc(rect(.34, .30, .05, pas=45), 1.50, 1.74, .04, noir).T(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 7.62], [0, 0, 0, 1.0]]))                                # depart moule de la gaine
    g = souple([(0, -1.60, 7.62), (.04, -1.88, 7.64), (.34, -2.10, 7.58), (.70, -2.28, 7.34), (.76, -2.42, 7.02), (.52, -2.51, 6.79), (.22, -2.57, 6.73), (.03, -2.61, 6.82), (0, -2.63, 6.92)], .21); n = len(g)
    p = p + balaye(g[:n - 2], .105, 10, "gaine") + balaye(g[n - 4:], np.array([.108, .125, .125, .100])[-len(g[n - 4:]):], 10, noir)                                      # gaine tressee, puis manchon thermoretractable
    k = int(np.argmin(np.linalg.norm(g - np.array([.52, -2.51, 6.79]), axis=1))); t = g[k + 1] - g[k - 1]; M = repere(g[k], t, (0, -1, 0))
    p = p + revolution([(-.09, .100), (-.09, .150), (.09, .150), (.09, .100)], 12, noir).T(M) + extrusion(rect(.36, .16, .03, .27, 0, 45), -.075, .075, fin="alu_brut").T(M @ rot("X", 90) @ tra(0, 0, 0)) + ecrou(.13, tige_=.05, fin="cadmium", n=10).T(repere(g[k] + np.array([.33, -.16, 0]), (0, 1, 0)))
    for t, coul in ((-.34, "fil_blanc"), (0, "fil_rouge"), (.34, "fil_bleu")):
        f = souple([(t * .12, -2.63, 6.90), (t * .7, -2.585, 7.00), (t, -2.60, 7.10), (t, -2.66, 7.18)], .12); p = p + balaye(f, .043, 8, "fil_blanc", bouts=False)
        p = p + balaye(np.array([(t, -2.638, 7.13), (t, -2.668, 7.185), (t, -2.672, 7.24)]), np.array([.058, .062, .045]), 8, coul)            # fut isole de la cosse
        B = np.array([[1, 0, 0, t], [0, 0, 1, -2.68], [0, -1, 0, R + .02], [0, 0, 0, 1.0]])
        p = p + revolution([(0, .115), (.022, .115), (.022, .05)], 12, "cuivre_etame").T(B) + ecrou(.135, tige_=.06, fin="cadmium", n=10).T(B @ tra(0, 0, .022))
    dos = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, R], [0, 0, 0, 1.0]])
    p = p + bloc(rect(1.34, .42, .05, pas=45), -2.862, -2.68, .025, "isolant").T(dos)
    for t in (-.51, -.17, .17, .51):
        p = p + bloc(rect(.045, .34), -2.70, -2.585, .012, "isolant").T(dos)
    for t in (-.60, .60):                                                                                                          # vis de la barrette
        p = p + bombee(.105, "cadmium", 10).T(dos @ tra(t, 0, -2.68))
    return somme([p.T(mat_pale(k, 0)) for k in range(5)])


def masses_equilibrage():
    """Petites masses d'equilibrage sur la face avant de la cloison, comme sur toutes les helices Hartzell : rondelles empilees sous une vis a six pans, a trois endroits [E]."""
    p = Piece(); a = -2.92 + .08
    for th, n in ((C.THETA_PALES[0] + 14.5, 3), (C.THETA_PALES[1] - 14.0, 1), (C.THETA_PALES[3] + 14.5, 2)):
        M = au(R_MASSES, th, a)
        for i in range(n):
            p = p + revolution([(0, .235), (.052, .235), (.056, .225), (.056, 0)], 18, "acier", ang0=0).T(M @ tra(.006 * i, -.004 * i, .058 * i))
        p = p + ecrou(.19, tige_=0, fin="cadmium", n=14).T(M @ tra(0, 0, .058 * n) @ rot("Z", 17 * n))
    return p


R_MASSES = 7.22                                                    # plat de la cloison, entre 6,74 et 7,75
'''
L.append((v, n))
remplace(S + "pieces_moyeu.py", L)
# --- pieces_pale : equerre, galet et roulement disparaissent aussi
t = open(S + "pieces_pale.py", encoding="utf-8").read().replace("\r\n", "\n")
remplace(S + "pieces_pale.py", [(bloc_de(t, "equerre"), ""), (bloc_de(t, "galet"), ""), (bloc_de(t, "roulement"), ""), ('"""Pale 86DB01B, pied metallique, contrepoids, equerre de tourillon, roulement.', '"""Pale 86DB01B, pied metallique, contrepoids.')])
