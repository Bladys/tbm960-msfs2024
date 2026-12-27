# -*- coding: utf-8 -*-
"""Nouvelles fonctions, deuxieme partie : vannes, actionneur, ferrures vertes.  Repris tel quel dans pieces_alentour.py par remplace.py."""
import neuf1 as _N1
globals().update({k: v for k, v in vars(_N1).items() if not k.startswith("__")})


# >>> debut
def _cable_vanne_carree():
    """Depart et sens du cable de la vanne carree : base sur la plaque en (-0,64 ; 2,55), corps qui part de la plaque et se couche vers le boitier de l'actionneur [V] (873, 874, 906 triangulees)."""
    return _q1() @ tra(-.64, 2.55, 1.63), np.array([0, 0, .42]), norme((-.66, .26, .70))


def _plein(prof, n=24, fin="alu_coule", seuil=35):
    """Piece de revolution FERMEE d'axe Z local ; prof comme pour _tour."""
    q, f, fins = [(prof[0][0], 0.0)], fin, [prof[0][2] if len(prof[0]) > 2 else fin]
    for e in prof:
        f = e[2] if len(e) > 2 else f; q.append((e[0], e[1])); fins.append(f)
    q.append((prof[-1][0], 0.0)); return revolution(q, n, fin, fins=fins, seuil=seuil)


def _vis_c(d=.15, fin="visserie", n=8):
    """Vis a tete cylindrique, six pans creux, coque fermee legere."""
    return _plein([(0, .84 * d), (.88 * d, .84 * d), (d, .73 * d), (d, .43 * d), (.52 * d, .36 * d)], n, fin, 25)


def _vis_b(d=.12, fin="visserie", n=8):
    """Vis a tete ronde a empreinte, coque fermee legere."""
    return _plein([(0, d), (.18 * d, d), (.42 * d, .80 * d), (.55 * d, .42 * d), (.36 * d, .30 * d)], n, fin, 50)


def _ecrou_f(d=.17, fin="visserie", rondelle=True, n=8, tige_=.36):
    """Ecrou six pans sur rondelle avec son bout de filet, coques fermees, base en z = 0."""
    e = .2 * d if rondelle else 0.0; h = e + .85 * d; p = _plein([(e, .92 * d), (h - .13 * d, .92 * d), (h, .78 * d)], 6, fin, 20) + _plein([(h - .02, .5 * d), (h + tige_ * d, .5 * d), (h + (tige_ + .1) * d, .38 * d)], n, fin, 30)
    return p + _plein([(0, 1.14 * d), (e, 1.14 * d)], 12, fin) if rondelle else p


def _collier_ferme(p, d, r, patte=(0, 1, 0), fin="gaine_noire", acier="inox", l=.5, lp=.55, vis=True, ep=.11, n=16):
    """Collier coussine FERME : bande de caoutchouc, feuillard, patte de fixation tournee vers 'patte' et son boulon."""
    b = r + ep; q = revolution([(-l / 2, r - .03), (-l / 2, b - .02), (-l / 2 + .02, b), (l / 2 - .02, b), (l / 2, b - .02), (l / 2, r - .03)], n, fin, ferme=True, seuil=50) + (revolution([(-l * .19, b - .02), (-l * .19, b + .03), (l * .19, b + .03), (l * .19, b - .02)], n, acier, ferme=True) if acier else Piece())
    q = q + bloc(rect(lp + .10, .13, .02, b + lp / 2 - .05), -l * .30, l * .30, .015, acier or "inox", bas=.015)
    if vis: q = q + (_ecrou_f(.14, tige_=.07) + _vis_c(.13).T(tra(0, 0, -.13) @ rot("X", 180))).T(repere((b + lp * .62, .065, 0), (0, 1, 0)))
    return q.T(repere(p, d, patte))


def _oreilles(R, D=1.478, re=.27, conge=.30, pas=30):
    """Contour d'une bride a quatre oreilles : cercle R, oreilles de rayon re a la distance D, raccords concaves [V]."""
    P, r = [], []; c = math.sqrt(R * R - re * re); b = math.degrees(math.asin(re / R))
    for k in range(4):
        a = math.radians(45 + 90 * k); u = np.array((math.cos(a), math.sin(a))); v = np.array((-u[1], u[0]))
        for e, f, g in ((c, -re, conge), (D + re, -re, re * .98), (D + re, re, re * .98), (c, re, conge)): P.append(tuple(u * e + v * f)); r.append(g)
        for t in np.linspace(b + 17, 73 - b, 3): P.append((R * math.cos(a + math.radians(t)), R * math.sin(a + math.radians(t)))); r.append(0)
    return adouci(P, r, pas)


def _repere_connecteur():
    """Repere du connecteur de l'actionneur : z le long du connecteur (vers l'arriere), y vers le haut ; base au milieu des trois vis mesurees sur la face arriere du boitier [V]."""
    Q = _q2(); return repere(_l(Q, -.02, 5.66, -1.56), _d(Q, .10, -.03, .994), _d(Q, 0, 1, 0))


def _connecteur_actionneur():
    """Connecteur visse directement sur le boitier [V] (892, 880) : bague bleue, corps bronze a pans, bague moletee, anneau poli, serre-cable a deux vis, etiquette, lien bleu, gaine a deux etages ; axe z, face du boitier en z = 0."""
    p = _plein([(-.12, .43), (.05, .43), (.07, .40)], 22, "acier_sombre", 40) + _plein([(.05, .425), (.19, .425)], 24, "nylon_bleu"); c = []
    for k in range(6):                                                                                                        # six meplats, six secteurs canneles
        c += [(.415 * math.cos(math.radians(60 * k + a)), .415 * math.sin(math.radians(60 * k + a))) for a in (-15, 15)] + [((.425 if i % 2 else .402) * math.cos(math.radians(60 * k + 20 + 5 * i)), (.425 if i % 2 else .402) * math.sin(math.radians(60 * k + 20 + 5 * i))) for i in range(5)]
    p = p + bloc(c, .18, .76, .03, "cadmium_jaune") + _plein([(.74, .385), (.87, .385), (.87, .44)], 24, "acier_usine", 30)
    c = [((.485 if i % 2 else .462) * math.cos(math.pi * i / 22), (.485 if i % 2 else .462) * math.sin(math.pi * i / 22)) for i in range(44)]; p = p + bloc(c, .86, 1.20, .025, "acier_usine", bas=.025)
    p = p + revolution([(1.19, 0), (1.19, .455), (1.21, .485), (1.38, .485), (1.42, .455), (1.42, .37), (1.36, .345), (1.24, .30), (1.22, .25), (1.22, 0)], 26, "inox_poli", seuil=35) + tige(1.1, 2.15, .155, 12, "gaine_noire")
    for s_ in (-1, 1):                                                                                                        # deux machoires et leurs deux vis
        p = p + bloc(adouci([(-.40, .13), (-.17, .13), (-.10, .165), (.10, .165), (.17, .13), (.40, .13), (.40, .27), (.20, .36), (-.20, .36), (-.40, .27)], .03, 45), 1.46, 1.74, .03, "acier_usine", bas=.03).T(rot("Z", 0 if s_ > 0 else 180))
        p = p + (tige(-.42, .50, .052, 8, "visserie") + _vis_c(.10).T(tra(0, 0, .28))).T(repere((s_ * .29, 0, 1.60), (0, 1, 0)))
    p = p + _plein([(1.90, .205), (2.08, .205)], 14, "cable_blanc") + ligature((0, 0, 2.11), (0, 0, 1), .185, (0, 1, .1), l=.12)
    return p + _plein([(2.08, .15), (2.10, .225), (2.50, .225), (2.55, .195), (2.58, .178), (3.05, .168), (3.10, .15)], 14, "gaine_noire", 45)


def _connecteur_carre():
    """Connecteur de la vanne carree [V] (906, 873) : embase ronde sombre a quatre vis, culot, bague a baionnette, serre-cable a deux vis, bande blanche a lien bleu ; repere de _cable_vanne_carree."""
    B, o, d = _cable_vanne_carree(); K = repere(o, d, (0, 1, 0))
    p = _plein([(-.01, .42), (.05, .42), (.07, .39)], 20, "acier_sombre", 40) + aux(_vis_c(.07), [polaire(.345, a) for a in (45, 135, 225, 315)], .06) + _plein([(.06, .30), (.26, .30), (.30, .27), (.42, .27), (.60, .19)], 18, "acier_usine", 35)
    q = _plein([(-.12, .24), (.06, .24), (.06, .30), (.09, .32), (.26, .32), (.29, .30), (.29, .22), (.62, .20)], 20, "inox_poli", 35) + _plein([(.55, .165), (.86, .165)], 12, "gaine_noire")
    for a in (0, 120, 240): q = q + bloc(rect(.10, .16, .03), .0, .035, .01, "nickel").T(rot("Z", a) @ repere((.315, 0, .175), (1, 0, 0), (0, 1, 0)))
    for s_ in (-1, 1): q = q + bloc(adouci([(-.30, .10), (-.12, .10), (-.07, .15), (.07, .15), (.12, .10), (.30, .10), (.30, .20), (.15, .27), (-.15, .27), (-.30, .20)], .03, 45), .42, .60, .02, "acier_usine", bas=.02).T(rot("Z", 0 if s_ > 0 else 180)) + _vis_c(.075, "inox_poli").T(repere((s_ * .22, .20, .51), (0, 1, 0)))
    return (p + (q + _plein([(.66, .185), (.80, .185)], 14, "cable_blanc")).T(K)).T(B)


def vannes_prelevement():
    """Vanne carree de regulation, vanne horizontale et son actionneur electrique sur sa console [V] : tout est place dans les reperes des deux axes d'air, cotes triangulees sur cinq vues a 0,1 in pres."""
    f, g, w = "boitier_beige", "alu_sable", "inox_soudure"; M = _q1(); Q = _q2(); L = lambda *p: _l(Q, *p); H = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])      # H : x vers le moteur, y vers l'avant, z vers le haut
    # vanne carree : bloc brosse dans sa longueur, filet de joint brique, embase et coiffe mate a epaulement, trois vis, vis des chants, connecteur
    p = bloc(rect(5.17, 3.05, .07, 1.075, .635), -.96, 1.63, .035, "champagne", bas=.035).T(M @ rot("Z", 90)); K_ = M @ tra(-.61, .18, 0)
    p = p + _plein([(1.60, 1.53), (1.665, 1.53), (1.68, 1.515), (1.68, 1.47)], 40, "rouge_brique", 60).T(K_) + _plein([(1.62, 1.485), (1.715, 1.485), (1.74, 1.46), (1.74, 1.27), (1.80, 1.235), (2.30, 1.205), (2.36, 1.15), (4.38, 1.03), (4.56, .995), (4.69, .92), (4.76, .81), (4.79, .66)], 40, f, 40).T(K_)
    p = p + aux(_vis_b(.115, "visserie", 10), [polaire(1.34, a) for a in (-86, 32, 152)], 1.735).T(K_)
    for x, y, a in ((.89, 3.15, 0), (.89, 1.75, 0), (-2.16, 3.15, 180), (-2.16, 1.75, 180), (.45, -1.51, -90)): p = p + _vis_b(.12, "visserie").T(M @ repere((x, y, .10), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)))
    p = p + _connecteur_carre()
    # vanne horizontale : tole de tete, joint dore, bride coulee a quatre oreilles, corps, bride arriere, joint noir, plaque inox du bulbe
    c0, c1_, c2_ = rect(2.64, 2.64, .27, pas=22.5), _oreilles(1.215), rect(2.60, 2.60, .25, pas=30); p = p + (bloc(c0, -2.62, -2.545, .02, "inox", bas=.02) + bloc(c2_, -2.55, -2.485, .0, "bronze") + bloc(c1_, -2.49, -2.09, .07, g, bas=.03)).T(Q)
    p = p + (_plein([(-2.12, 1.225), (-2.06, 1.21), (-1.97, 1.19), (.28, 1.19), (.34, 1.205), (.70, 1.205)], 36, g, 40) + bloc(c1_, .36, .69, .03, g, bas=.07) + bloc(rect(2.52, 2.52, .22, pas=30), .68, .765, .0, "interieur_noir") + bloc(rect(2.64, 2.64, .20, pas=30), .76, .87, .02, "inox", bas=.02)).T(Q)
    q = [(a, b) for a in (-1.045, 1.045) for b in (-1.045, 1.045)]; p = p + (aux(_plein([(0, .115), (.05, .115), (.085, .08), (.065, .05)], 12, "inox", 60), q, -2.09) + aux(_plein([(0, .235), (.045, .235)], 14, "cadmium_clair") + _vis_c(.185, "visserie", 10).T(tra(0, 0, .045)), q, .87)).T(Q) + aux(_ecrou_f(.15), q, 0).T(Q @ tra(0, 0, -2.62) @ rot("X", 180)) + aux(_ecrou_f(.15), q, 0).T(Q @ tra(0, 0, .36) @ rot("X", 180))
    F_ = np.array([(-1.10, 1.00, 1.05), (-1.20, .82, .97), (-1.24, .3, .93), (-1.24, -.3, .93), (-1.20, -.82, .97), (-1.10, -1.00, 1.05)]); p = p + balaye(np.array([L(*v) for v in F_]), .016, 4, "inox_poli")      # [V] fil frein entre les deux vis exterieures (874, 906)
    for s_ in (1, -1):                                                                                                         # [V] goujons a double ecrou couverts de vernis orange, au ras du corps (873, 874, 906)
        p = p + (bloc(enveloppe([(-.59, s_ * 1.33, .20), (-.30, s_ * 1.05, .22)], 14), -.20, .12, .03, g, bas=.03) + (tige(-1.12, -.18, .085, 8, "visserie") + _plein([(-1.04, .12), (-1.02, .17), (-.86, .175), (-.82, .13)], 8, "cuivre", 50) + _plein([(-.62, .14), (-.58, .185), (-.38, .185), (-.35, .14)], 6, "cuivre", 50) + _plein([(-.34, .20), (-.30, .20)], 12, "visserie")).T(tra(-.59, s_ * 1.33, .10))).T(Q)
    # bossages haut et bas, chapeau jaune, tige de commande et sa rotule sur l'axe de l'actionneur
    Y = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
    p = p + (_plein([(.95, .74), (1.17, .675), (2.02, .655), (2.08, .62)], 30, "alu_coule", 30) + _plein([(2.06, .30), (2.21, .30), (2.24, .27)], 6, "cadmium_clair", 25)).T(Y) + _plein([(.95, .72), (1.20, .60), (1.32, .55), (1.93, .545), (1.99, .50)], 26, "alu_coule", 30).T(Y @ rot("X", 180))
    B = Q @ tra(-.03, 3.45, 0); a, b = L(-.01, 3.40, -.16), L(0, 2.20, 0); d = b - a; n_ = float(np.linalg.norm(d))
    p = p + (tige(0, n_, .082, 10, "inox") + six_pans(.24, .26, fin="visserie", z0=.16, deux_faces=True)).T(repere(a, d)) + _plein([(-.17, .10), (-.13, .15), (-.05, .185), (.05, .185), (.13, .15), (.17, .10)], 14, "acier_usine", 60).T(repere(a, Z2)) + tige(-.02, .20, .115, 10, "acier_usine").T(repere(a, d))
    # console en tole : dessus en deux largeurs, fond, face avant, joue exterieure en gousset boulonnee au corps
    c = "vert_fonderie"; p = p + bloc(adouci([(-1.31, 4.96), (-1.06, 2.60), (.55, 2.60), (.55, .55), (1.24, .55), (1.24, 4.96)], .04, 45), 1.97, 2.05, .02, c, bas=.02).T(H) + bloc([(-1.30, 4.95), (-1.05, 2.60), (-.99, 2.60), (-1.24, 4.95)], 1.87, 1.98, .015, c, bas=.015).T(H) + boite((1.16, 1.24), (.60, 4.96), (.84, 1.98), c, .015).T(H) + boite((-1.31, 1.24), (4.88, 4.96), (.88, 1.98), c, .015).T(H)
    p = p + bloc(adouci([(-2.60, 2.04), (-2.60, .86), (-.40, .78), (-.40, 1.55)], [.02, .05, .05, .15], 30), -.03, .03, .012, c, bas=.012).T(Q @ np.array([[0, 0, 1, -.98], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]]) @ np.diag([-1.0, 1, -1, 1])) + boite((-1.05, -.50), (2.57, 2.63), (.88, 2.0), c, .012).T(H)
    # jambes du corps d'actionneur, bride d'acier serree au sommet de la vanne, ecrou dore dessous
    for x, y in ((-1.13, 2.61), (-.92, 1.25), (.98, 1.25), (.98, 2.61)): p = p + _plein([(2.04, .20), (2.10, .20), (2.12, .15), (3.12, .15)], 14, "plaque_grise", 30).T(H @ tra(x, y, 0))
    p = p + bloc(enveloppe([(-.94, 1.25, .20), (-.20, .42, .20)], 14), 2.055, 2.135, .02, "inox_poli", bas=.02).T(H) + _ecrou_f(.14, "cadmium_jaune").T(H @ tra(-.94, 1.25, 1.97 + .085) @ rot("X", 180)) + _ecrou_f(.13).T(H @ tra(-1.15, 2.61, 1.97) @ rot("X", 180))
    # actionneur : boitier tourne de 1,9 degre, semelle debordante, corps gris a fond rond, joue arriere, moteur
    A = H @ rot("Z", 1.87); c = adouci([(-1.41, 1.60), (1.05, 1.60), (1.05, 6.45), (-1.41, 6.45)], [.30, .30, .16, .16], 18); p = p + loft([np.array([(*q_, z) for q_ in rentre(c, d_)]) for d_, z in ((0, 4.83), (0, 6.42), (.025, 6.52), (.08, 6.60), (.16, 6.65), (.25, 6.67))], f, bouts=(True, True)).T(A)
    p = p + bloc(adouci([(-1.47, 1.95), (-1.33, 1.80), (-1.03, 1.02), (1.20, 1.02), (1.20, 6.51), (-1.47, 6.51)], [.05, .05, .05, .08, .08, .08], 30), 4.755, 4.835, .015, f, bas=.015).T(A) + bloc(rect(.55, 1.75, .04, .62, 4.9), 6.665, 6.685, .006, "alu_brut").T(A)      # etiquette argentee du dessus, muette
    u = adouci([(-.92, 4.76), (-.92, 2.60), (1.02, 2.60), (1.02, 4.76)], [.02, .965, .965, .02], 15); v = adouci([(-1.06, 4.76), (-1.06, 2.54), (1.12, 2.54), (1.12, 4.76)], [.02, 1.08, 1.08, .02], 15)
    p = p + (bloc(u, -.98, -.89, .02, f, bas=.02) + bloc(v, -3.36, -.97, .04, "fonte_reducteur", bas=.08)).T(Q)
    p = p + (_plein([(-.90, .60), (-.86, .60), (-.85, .52), (-.79, .50), (-.74, .43), (-.73, .20), (-.52, .19), (-.50, .15)], 28, "acier_usine", 30) + aux(_vis_b(.095, "or_anodise"), [(.07, .58), (-.58, -.48), (.86, -.40)], -.89) + _vis_b(.13, "jaune_vif").T(tra(.0, .06, -.50)) + bloc(enveloppe([(0, 0, .17), (.05, -.05, .16)], 12), -.50, -.34, .02, "acier_usine")).T(B)
    C_ = Q @ tra(-.24, 3.68, 0); p = p + (_plein([(-6.55, .22), (-6.48, .45), (-6.35, .66), (-6.15, .83), (-5.88, .93), (-5.55, .96), (-3.30, .96)], 34, "champagne", 40) + somme([(extrusion([(q_[0], q_[1]) for q_ in [polaire(1.03, a_ + t_) for t_ in (-34, -17, 0, 17, 34)] + [polaire(.94, a_ + t_) for t_ in (34, 0, -34)]], -3.72, -3.34, [], "or_anodise") + _vis_b(.10, "or_anodise").T(repere((*polaire(1.03, a_ + 14), -3.55), (*polaire(1, a_ + 14), 0)))) for a_ in (172, 292, 52)])).T(C_)
    for x, y, z in ((-.85, 1.34, 4.835), (1.0, 1.10, 4.835), (1.10, 3.8, 4.835), (1.10, 6.1, 4.835)): p = p + _vis_b(.10, "or_anodise").T(H @ tra(x, y, z))
    for s_, y in ((-2.60, 5.31), (-6.14, 5.20)): p = p + (_plein([(0, .19), (.05, .19)], 14, "inox") + _vis_c(.17, "inox", 10).T(tra(0, 0, .05))).T(repere(_l(A, -1.41, -s_ - .05, y), _d(A, -1, 0, 0)))
    # connecteur de l'actionneur, visse sur la face arriere du boitier par quatre vis
    N = _repere_connecteur(); p = p + _connecteur_actionneur().T(N) + aux(_vis_c(.12, "visserie"), [(a_, b_) for a_ in (-.43, .43) for b_ in (-.43, .43)], -.03).T(N)
    # commande de la vanne : piquage sur le coude de la ligne basse, raccord union, tube champagne, ecrou sur le col de la branche verticale [V] (874, 906) ; les deux piquages sont [E]
    T_ = souple([V(18.62, -3.42, 36.02), V(18.52, -3.92, 36.75), V(18.42, -3.80, 38.0), V(18.35, -3.42, 39.9), V(18.2, -2.84, 42.5), V(18.1, -2.35, 45.0), V(18.05, -1.97, 47.0), V(18.06, -1.62, 48.5), V(18.22, -1.32, 49.35), V(18.52, -1.08, 49.98)], .1); lt = float(longueur(T_)[-1])
    p = p + _coque(T_, [(.30, .25), (.62, .25, w), (.75, .225, "champagne"), (3.75, .225)], 16, ang=12) + _coque(T_, [(3.70, .10), (-.05, .10)], 12, "champagne", ang=10, lmax=9)
    for t_, q_ in ((3.42, six_pans(.52, .26, fin="nickel", deux_faces=True)), (3.73, six_pans(.56, .58, fin="nickel", deux_faces=True) + _plein([(.56, .20), (.72, .19), (.80, .11)], 12, "nickel", 40)), (lt - .42, six_pans(.34, .22, fin="nickel", deux_faces=True) + _plein([(.20, .15), (.42, .16)], 12, "nickel"))): p = p + q_.T(repere(*au_long(T_, t_)))
    # sonde de la ligne basse [V] : corps noir, bague bleue, connecteur, equerre d'acier a deux vis sur le barillet
    a, b = V(17.72, -4.86, 43.46), V(15.0, -4.72, 43.60); d = norme(b - a); p = p + (bloc(rect(.92, .92, .12), -.10, -.02, .015, "acier_usine", bas=.015) + _plein([(-.02, .40), (.16, .40), (.20, .34), (1.05, .34), (1.06, .345, "nylon_bleu"), (1.22, .345), (1.23, .30, "acier_sombre"), (1.75, .30), (1.80, .33), (2.05, .33), (2.10, .24), (2.70, .20)], 18, "gaine_noire", 35) + aux(_vis_b(.07), [polaire(.33, a_) for a_ in (40, 140, 220, 320)], .16)).T(repere(a, d, (0, 1, 0)))
    K = repere(a + d * 2.62, d, (0, 1, 0))
    for s_ in (-1, 1): p = p + bloc(adouci([(-.30, .11), (.30, .11), (.24, .24), (-.24, .24)], .04, 45), 0, .20, .02, "acier_usine", bas=.02).T(K @ rot("Z", 0 if s_ > 0 else 180)) + _vis_c(.085, "inox_poli").T(K @ repere((s_ * .21, .22, .10), (0, 1, 0)))
    o, e = _ligne_basse(4.35), norme(_bas(37.4) - _bas(47.2)); u = a - d * .06; K = repere((u + o) / 2, norme(np.cross(e, u - o)), u - o); l_ = float(np.linalg.norm(u - o)); p = p + bloc(adouci([(-l_ / 2 + .80, -.34), (l_ / 2, -.40), (l_ / 2, .40), (-l_ / 2 + .80, .34)], .05, 45), -.05, .05, .015, "acier_usine", bas=.015).T(K) + aux(_ecrou_f(.12), [(l_ / 2 - .45, -.16), (l_ / 2 - .45, .16), (-l_ / 2 + 1.05, 0)], .05).T(K)
    return p


def _platine_avant():
    """Repere de la platine verte du coin avant bas : x vers la peau, y vers le bas, z vers l'arriere."""
    return repere(V(20.59, -3.0, 32.0), (.24, -.01, -.97), (.97, -.05, .24))


def ferrures_vertes():
    """Ferrures en alliage leger, primaire vert [V] (873, 874, 876, 906) : support de la vanne horizontale et ses deux douilles, jambe boulonnee sur l'equerre du radiateur, tirant dore, gousset avant, carter creme du coin avant."""
    f = "primaire_vert"; Q = _q2(); L = lambda *p: _l(Q, *p); G = Q @ np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])      # G : x vers l'arriere, y vers le haut, z vers l'exterieur ; contour releve dans le plan x = 1,75 de la vanne
    c = adouci([(-2.40, 1.55), (-2.05, 2.02), (-.45, 2.17), (-.02, 2.07), (.72, 1.38), (1.72, 1.49), (2.12, 1.38), (2.21, .15), (2.14, -.70), (2.44, -1.95), (.60, -2.12), (-.90, -2.42), (-2.55, -2.40)], [.2, .25, .25, .25, .35, .2, .26, .5, .5, .28, .5, .3, .3], 22.5)
    p = bloc(c, -1.80, -1.71, .03, f, bas=.03, trous=[[(-1.0 + .42 * math.cos(t), .1 + .62 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]][::-1]]).T(G)
    p = p + bloc(adouci([(1.05, 1.28), (1.98, 1.30), (2.07, .15), (2.01, -.72), (2.27, -1.78), (1.18, -1.88)], [.15, .2, .4, .4, .22, .2], 22.5), -1.73, -1.60, .07, f).T(G) + bloc(adouci([(-2.36, -1.52), (-1.42, -1.52), (-1.42, -1.95), (-2.36, -2.2)], .08, 45), -1.73, -1.62, .04, f).T(G)      # plage arriere en relief, talon du bas
    for a_, b_ in (((.62, 1.36), (.80, -1.90)), ((-.30, 2.02), (-.12, -2.0))): p = p + balaye(droite(_l(G, *a_, -1.72), _l(G, *b_, -1.72)), .055, 8, f)      # nervures
    # bloc arriere ou passe le bras inferieur du bati : encoche ronde ouverte vers l'arriere, joint noir, contre-plaque a coins ronds [V] (865, 874, 877, 906 dans le meme plan a 0,1 in)
    e_ = [(2.65 - .74 * math.cos(math.radians(a)), -.13 + .74 * math.sin(math.radians(a))) for a in np.linspace(90, -90, 13)]; K_ = [(1.30, -1.62), (2.78, -1.70), (2.78, -.87)] + e_[::-1] + [(2.78, .61), (2.78, 1.36), (1.30, 1.22)]
    p = p + bloc(K_, -3.05, -1.93, .035, f).T(G)
    for a_ in ([(2.86, .61), (3.23, .64), (3.23, 1.37), (2.86, 1.36)], [(2.86, -1.70), (3.25, -1.72), (3.25, -.90), (2.86, -.87)]):
        h_ = adouci(a_, [0, .06, .30, 0] if a_[0][1] > 0 else [0, .30, .06, 0], 30); y0, y1 = min(y for _, y in a_), max(y for _, y in a_); p = p + bloc(h_, -3.05, -1.93, .05, f).T(G) + boite((2.77, 2.87), (y0 + .04, y1 - .04), (-3.0, -1.98), "interieur_noir").T(G)
    for x, y in ((1.36, .78), (1.62, -1.22)):                                                                                  # deux boulons a goupille
        O = G @ tra(x, y, -1.60); p = p + _ecrou_f(.165, "cadmium_jaune", tige_=.62).T(O) + balaye(np.array([(O @ [*v, 1])[:3] for v in ((-.14, -.05, .205), (.13, .05, .205), (.24, .17, .20), (.30, .30, .16))]), .022, 5, "inox_poli")
    for z, h_ in ((-2.29, .42), (.26, .40)):                                                                                   # bras vers les deux brides de la vanne
        for y in (-1.045, 1.045): p = p + bloc(adouci([(-.17, 1.02), (.17, 1.02), (.17, 1.76), (-.17, 1.76)], .05, 45), y - .24, y + .24, .04, f, bas=.04).T(Q @ np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, z], [0, 0, 0, 1.0]]))
    # jambe : tube vert, tete aplatie boulonnee sur la plaque, oeil du bas boulonne sur l'equerre du radiateur d'huile [E]
    J = souple([L(1.98, -1.30, .10), L(1.98, -2.05, .20), V(17.08, -2.2, 50.72), V(17.45, -4.3, 50.48), V(17.92, -6.9, 50.18), V(18.05, -8.3, 50.12), V(18.0, -11.0, 50.30), V(17.62, -14.0, 50.95)], .1); lj = float(longueur(J)[-1]); e_ = norme(_d(Q, 1, 0, 0))
    p = p + _coque(J, [(0, .15), (.55, .20), (1.30, .27), (-.80, .27), (-.45, .20), (-.0, .15)], 18, f, ang=9, lmax=7)
    t0, t1 = norme(J[0] - J[9]), norme(J[-1] - J[-10]); u0 = norme(e_ - (e_ @ t0) * t0); p = p + bloc(enveloppe([(-.60, 0, .30), (.30, 0, .30)], 14), -.17, .06, .02, f, bas=.02).T(repere(J[0], u0, t0)) + _ecrou_f(.17, "cadmium_jaune").T(repere(_l(Q, 1.70, -1.30, .10), -e_))
    M = _repere_radiateur(); W = lambda *v: _l(M, *v); o = W(-4.75, 2.42, -.25); n = _d(M, 0, 1, 0); x_ = np.array((1.0, 0, 0)); x_ = norme(x_ - (x_ @ t1) * t1); K = repere(J[-1], x_, t1)
    p = p + bloc(enveloppe([(-.35, 0, .27), (.42, 0, .30)], 14), -.09, .09, .02, f, bas=.02).T(K)
    q = J[-1] + t1 * .42; p = p + (tige(-.34, .30, .085, 8, "visserie") + _vis_c(.16).T(tra(0, 0, .22)) + _ecrou_f(.15).T(tra(0, 0, -.18) @ rot("X", 180))).T(repere(q, x_))
    for s_ in (-1, 1):                                                                                                         # deux flasques de l'equerre, de l'oeil au sol
        u = o + x_ * (s_ * .135) - n * .02; m = q + x_ * (s_ * .135); d = norme(u - m); r_ = repere(m, x_ * s_, d); l_ = float(np.linalg.norm(u - m)); p = p + bloc(adouci([(-.30, -.27), (l_ - .02, -.75), (l_ - .02, .75), (-.30, .27)], [.26, .05, .05, .26], 30), -.035, .045, .012, f, bas=.012).T(r_)
    p = p + (bloc(rect(1.9, 1.5, .18), -.04, .06, .02, f) + aux(_ecrou_f(.13), [(a, b) for a in (-.72, .72) for b in (-.50, .50)], .06)).T(repere(o, n, (0, 0, -1)))
    # collier noir et tirant dore qui va au caisson
    k = int(np.argmin(np.abs(J[:, 1] + 4.95))); q = J[k]; t = norme(J[k + 5] - J[k - 5]); w = V(16.97, -5.45, 50.58); u = norme((w - q) - ((w - q) @ t) * t); v = norme(np.cross(t, u)); p = p + _collier_ferme(q, t, .27, tuple(u), "gaine_noire", "cadmium_jaune", l=.62, lp=.75, ep=.13, vis=False); a = w + np.array([.10, .03, -.12]); b = V(22.46, -4.05, 55.80)
    p = p + (_plein([(-.17, .29), (.17, .29)], 18, "bronze", 30) + six_pans(.34, .16, fin="visserie", z0=.17, deux_faces=True)).T(repere(w, v)) + balaye(droite(a, b), .095, 12, "champagne") + (six_pans(.30, .30, fin="nickel", deux_faces=True) + _plein([(-.34, .16), (.02, .17)], 12, "champagne")).T(repere(a + norme(b - a) * .45, b - a))      # [V] rondelle (16,97 ; -5,45 ; s 50,6) et tige champagne de 0,19 in, devant la grosse gaine, jusqu'a l'arete avant du caisson (906)
    # gousset vertical derriere le coude en U : [V] (874, 906) il monte derriere la gaine de l'alternateur, chant arriere vertical en (13,2 ; s 35,85), lumiere ovale de 0,95 x 1,27 in en (13,6 ; -0,75 ; s 34,25)
    X = repere(V(13.20, 0, 35.85), (.970, 0, -.2425), (-.2425, 0, -.970)); c = adouci([(-3.05, -2.9), (-2.55, -3.6), (-.55, -3.6), (0, -3.05), (0, 3.80), (-1.15, 3.80), (-1.42, 2.3)] + [(-2.50 + 1.02 * math.cos(math.radians(a)), .80 + 1.02 * math.sin(math.radians(a))) for a in (48, 24, 0, -24, -48, -72, -96, -120)] + [(-3.05, -.22)], .16); p = p + bloc(c, 0, .10, .02, f, trous=[[(-1.65 + .475 * math.cos(t), -.75 + .635 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]][::-1]]).T(X) + boite((-3.05, -2.95), (-2.8, -.28), (-.62, .05), f, .02).T(X)      # grande echancrure : la ligne d'air de l'avant la traverse
    p = p + aux(_vis_b(.10, "alu_brut"), [(-2.80, y) for y in (-2.5, -1.6, -.6)] + [(-.30, -3.0), (-.95, -3.4), (-1.9, -3.4)], .10).T(X)
    Y = repere(V(13.5, 0, 37.0), (0, 1, 0), (.35, 0, -.94)); p = p + _plein([(-2.15, .44), (-2.13, .46), (-1.12, .46), (-1.10, .44)], 20, f, 30).T(Y) + _plein([(-3.05, .30), (-2.97, .39), (-2.85, .43), (-2.13, .43)], 20, "mastic_creme", 50).T(Y) + bloc(rect(.55, .55, .05), .44, .47, .01, "jaune_vif").T(Y @ tra(0, 0, -1.55) @ rot("Y", 90))      # [V] corps cylindrique clair a etiquette jaune, muette, juste derriere (874, 906)
    # coin avant bas de la baie, derriere le joint : platine verte sur le cadre avant, carter creme moule a trois vis bronze, bouton noir a deux points blancs [V] ; la boite creme en surplomb a ete retiree, la video ne montre rien la
    Y = _platine_avant(); c = adouci([(-1.55, -2.0), (-4.45, -2.42), (-5.35, -.4), (-6.35, 1.35), (-6.45, 3.3), (-.95, 3.3), (-.95, 1.72), (-1.25, 1.28), (-1.83, .86), (-1.68, -.33)], [.38, .38, .3, .3, .1, .1, .25, .2, .25, .3])      # x vers la peau, y vers le bas, z vers l'arriere
    p = p + bloc(c, .02, .10, .02, f).T(Y) + bloc(adouci([(-1.95, -1.27), (-4.62, -1.72), (-5.10, -.10), (-5.28, 1.0), (-5.98, 1.65), (-6.05, 3.2), (-1.20, 3.2), (-1.24, 2.2), (-1.36, 1.85), (-1.78, 1.32), (-2.02, .62)], [.30, .30, .2, .25, .25, .1, .1, .1, .2, .2, .3]), .10, .26, .05, "mastic_creme", bas=.02).T(Y)
    p = p + bloc(adouci([(-2.45, -.95), (-4.2, -1.2), (-4.5, .75), (-2.55, .80)], .25), .24, .40, .10, "mastic_creme", bas=.02).T(Y)
    for x, y in ((-2.52, -.90), (-1.83, 1.76), (-4.74, .25)):
        p = p + (_plein([(.20, .27), (.33, .27), (.35, .24)], 18, "bronze") + _vis_b(.17, "cadmium_jaune", 10).T(tra(0, 0, .34))).T(Y @ tra(x, y, 0))
    # patte qui porte le bout avant de la gaine a fil blanc, boulonnee au bas de la platine [E]
    p = p + bloc(adouci([(-5.55, 2.80), (-2.65, 2.80), (-3.0, 4.3), (-3.25, 5.75), (-4.95, 5.75), (-5.2, 4.3)], [.12, .12, .4, .45, .45, .4]), .10, .19, .02, f, bas=.0, trous=[[(-4.1 + .36 * math.cos(t), 4.95 + .36 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]][::-1]]).T(Y) + aux(_ecrou_f(.14), [(-5.15, 3.05), (-4.1, 3.05), (-3.05, 3.05)], .19).T(Y)
    p = p + bloc(rect(.92, 1.86, .455, -.98, -.03), -.02, .34, .09, "gaine_noire", bas=.02).T(Y) + aux(_plein([(.32, .085), (.36, .075), (.37, .04)], 10, "peinture_blanche"), [(-1.05, -.14), (-1.0, .30)], 0).T(Y)
    return p
# <<< fin
