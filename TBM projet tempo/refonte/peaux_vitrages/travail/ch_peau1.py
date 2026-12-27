import re
L = [
# ---- en-tete
('''"""Peau du fuselage : neuf panneaux de tole (trois troncons x flanc gauche, flanc droit, ventre), panneau visse de droite, feuillure du joint de capot.
''', '''"""Peau du fuselage : neuf panneaux de tole (trois troncons x flanc gauche, flanc droit, ventre), panneau visse de droite, feuillure du joint de capot, joints et rangs de rivets.
Maille : une grille de quadrangles commune aux neuf panneaux (maille_peau.py), sur la surface sans defaut de reflet (surface_lisse.py). Joints et rivets : bandes de la planche commun/tole (bandes_lisses.py), plus rien n'est grave dans la peinture.
'''),
('''import cotes_train as KT                                                         # l'ouverture du puits est celle du train avant
from geo import *
''', '''import cotes_train as KT                                                         # l'ouverture du puits est celle du train avant
import maille_peau as MP
from geo import *
'''),
('''def theta_joint(troncon, a):
    """angle (cote gauche) du joint longitudinal inferieur."""
    P = np.array(F.JOINT_BAS[troncon])[::-1]; return S.theta_y(np.interp(a, P[:, 1 - 1], P[:, 1]), a, 1)
''', '''theta_joint = MP.theta_joint                                                     # angle (cote gauche) du joint longitudinal inferieur
'''),
('''def bord_avant(t):
    """abscisse a du bord avant de la peau aux angles t : le joint du capot recule de .039 po par pouce de hauteur au-dessus de y -6,4 (pieces_capot.sar), jeu de .063 po : la fente vue fait .12 po (N330KT, .11 a .12) [M]."""
    t = np.atleast_1d(np.asarray(t, float)); y = S.point(T.tour(t), np.full(len(t), F.A_JOINT), 0)[:, 1]; return -3.85 - np.maximum(69.40, 69.65 + .039 * y) - .063
''', '''bord_avant = MP.bord_avant                                                       # abscisse a du bord avant de la peau aux angles t
'''),
# ---- panneaux
('''def panneau_peau(nom, troncon, cote, maille=(1.4, 3.4), dos=True):
    k = T.Carte(T0[cote]); C = T.propre(T.direct(k.de_theta(contour_panneau(troncon, cote)))); a0, a1 = F.STATIONS[troncon]; H = []
    for n in OUVERTURES.get(cote, []):
        q, c = trou_de(n)
        if a1 < c[:, 1].mean() < a0: assert a1 < c[:, 1].min() and c[:, 1].max() < a0, n; H.append(k.de_theta(np.stack([T.tour(q.theta(c[:, 0], c[:, 1])), c[:, 1]], 1)))
    if troncon == "AV" and cote == "V": w = np.linspace(0, 2 * PI, 25)[:-1]; H.append(k.dessous(np.stack([PURGE[0] + PURGE[2] * np.cos(w), PURGE[1] + PURGE[2] * np.sin(w)], 1)))
    for n, P in _trous_modules():
        c = k.de_theta(P)
        if a1 < c[:, 1].min() and c[:, 1].max() < a0 and T.dedans(c, C).all(): H.append(c); print("  trou", n, "dans", nom)
    H = importlib.import_module("trous_fus_porte_pilote").fusionne(H)                # les entailles des charnieres s'ouvrent dans la baie
    pl = []
    if troncon == "AV" and cote in "GD":           # arete de la couture basse du cadre de pare-brise
        st = np.linspace(0, float(S._verriere()[3][-1]), 90); pl = [k.de_theta(np.stack([st * (1 if cote == "G" else -1), S.a_couture(st)], 1))]; pl = [pl[0][(np.min([T.distance(pl[0], h) for h in H], axis=0) > .12) & (T.distance(pl[0], C) > .05)]]
    o = T.tole(nom, k, T.decale(C, .003), H, d0=-F.EP_PEAU, d1=0.0, maille=maille, biseau=.003, fin="ventre_ext" if cote == "V" else "fuselage_ext", fin_dos="primaire_vert", dos=dos, pliures=pl, bord=(3.0, 3.0)); reduit_dos(o); return o
''', '''DOS = ("soute", "pilote", "cabine", "issue", "porte_filtre", "trappe_elt", "ram_air")      # ouvertures dont le dos de la tole se voit, porte ouverte : il y reste sur 1,6 po


def trous_panneau(troncon, cote):
    """ouvertures d'un panneau : [(nom, contour ferme (theta, a))], les entailles des charnieres de la porte pilote reunies a sa baie."""
    k = T.Carte(T0[cote]); a0, a1 = F.STATIONS[troncon]; H, N = [], []; C = T.propre(T.direct(k.de_theta(contour_panneau(troncon, cote))))
    for n in OUVERTURES.get(cote, []):
        q, c = trou_de(n)
        if a1 < c[:, 1].mean() < a0: assert a1 < c[:, 1].min() and c[:, 1].max() < a0, n; H.append(k.de_theta(np.stack([T.tour(q.theta(c[:, 0], c[:, 1])), c[:, 1]], 1))); N.append(n)
    if troncon == "AV" and cote == "V": w = np.linspace(0, 2 * PI, 25)[:-1]; H.append(k.dessous(np.stack([PURGE[0] + PURGE[2] * np.cos(w), PURGE[1] + PURGE[2] * np.sin(w)], 1))); N.append("purge")
    for n, P in _trous_modules():
        c = k.de_theta(P)
        if a1 < c[:, 1].min() and c[:, 1].max() < a0 and T.dedans(c, C).all(): H.append(c); N.append(n); print("  trou", n, "dans", troncon, cote)
    L = []
    for m in importlib.import_module("trous_fus_porte_pilote").fusionne(H):
        i = [j for j, h in enumerate(H) if T.dedans(h.mean(0)[None], m)[0]]; L.append((N[max(i, key=lambda j: np.ptp(H[j], 0).prod())], np.stack([k.theta(m[:, 0], m[:, 1]), m[:, 1]], 1)))
    return L


def panneau_peau(nom, troncon, cote, maille=None, dos=True):
    """un des neuf panneaux. dos=False : aucun dos (essais)."""
    enc = ar = None
    if troncon == "AV" and cote == "V":            # echancrure du puits du train avant
        C = bord_puits(); t = S.theta_x(C[:, 0], C[:, 1], True); t[-1] = PI; enc = np.r_[np.stack([t, C[:, 1]], 1), np.stack([2 * PI - t, C[:, 1]], 1)[::-1][1:]]; enc[[0, -1], 1] -= MP.BISEAU
    if troncon == "AR":                            # le cone de queue part exactement de ces points
        b = bord_transversal(F.A_QUEUE); tj = float(theta_joint("AR", F.A_QUEUE)); ar = b[b <= tj + 1e-9] * (1 if cote == "G" else -1) if cote in "GD" else np.r_[b[b >= tj - 1e-9], (2 * PI - b[b >= tj - 1e-9])[::-1][1:]]
    o = MP.panneau(nom, troncon, cote, trous_panneau(troncon, cote), "ventre_ext" if cote == "V" else "fuselage_ext", dos=DOS if dos else (), encoche=enc, arriere=ar); reduit_dos(o); return o
'''),
('''def vis_panneau_droit(d=.36):
    """32 vis fraisees du panneau fixe de droite, relevees sur la photo de N961PG (fichier vis_panneau.npy : x, y, a)."""
    X = np.load(os.path.join(ICI, "vis_panneau.npy")); k = T.Carte(-95); return T.seme(T.vis_fraisee(d, "acier_nu"), [M @ rot("Z", 37 * i) for i, M in enumerate(T.reperes(k, k.de_points(X), .0))])
''', '''def vis_panneau_droit(o):
    """32 vis fraisees en acier du panneau fixe de droite, relevees sur la photo de N961PG (fichier vis_panneau.npy : x, y, a) ; tetes en decalcomanie, dans leur metal quelle que soit la livree."""
    import bandes_lisses as BL
    q = BL.Pose(BL.Sol([o])); q.vis(np.load(os.path.join(ICI, "vis_panneau.npy")), "vis_inox"); return q.objet("PEAU_VIS_PANNEAU", "U")
'''),
('''    pr = [(.0, -.030), (.004, -.012), (.022, -.006), (.10, -.045), (.10, -.18), (.08, -.20), (.02, -.20), (.0, -.18)]; p''', '''    pr = [(-.05, -.030), (-.05, -.004), (.004, -.002), (.042, -.012), (.078, -.040), (.10, -.085), (.10, -.18), (.08, -.20), (.02, -.20), (.0, -.18)]; p'''),
# ---- joints et rivets
('''# ------------------------------------------------------------------ joints et rivets, peints dans la texture
''', '''# ------------------------------------------------------------------ joints et rivets, en bandes de relief (planche commun/tole)
'''),
('''def _trace(genre, th, a, marge=.9, pas_max=1.8, coupe=False, **k):
    """polyligne (theta, a) decoupee aux ouvertures -> dictionnaires de LIGNES. coupe''', '''def _trace(genre, th, a, marge=.9, pas_max=.45, coupe=False, **k):
    """polyligne (theta, a) decoupee aux ouvertures -> dictionnaires de traces(). coupe'''),
('''def LIGNES():
    """joints entre toles et rangees de rivets fraises. Pas''', '''LIGNES = []                                                                      # plus rien n'est grave dans la peinture : joints et rivets sont poses en bandes


def traces():
    """lignes des joints entre toles et des rangees de rivets fraises. Pas'''),
('''def pieces():
    L = []; d = lambda''', '''def bandes(panneaux):
    """joints, puis rangs de rivets, poses sur les panneaux construits : une piece de relief par troncon. Un rang s'arrete devant un joint et ne coupe jamais un rivet ; rien sous l'aile, les karmans ni l'arete dorsale."""
    import bandes_lisses as BL
    q = {t: BL.Pose(BL.Sol([o for o in panneaux if o.name.startswith("PEAU_" + t)])) for t in F.STATIONS}; E = [l for l in traces()]
    for l in sorted(E, key=lambda l: (l["genre"] != "joint", l["genre"] != "joint" and l["long"])):
        P = np.array(l["P"]); P = P[~cache(P)] if cache(P).any() and False else P
        for t, (a0, a1) in F.STATIONS.items():
            for R in _morceaux(P, (P[:, 2] <= a0 + .3) & (P[:, 2] >= a1 - .3) & ~cache(P)):
                if l["genre"] == "joint": q[t].ligne(R, "joint_tole")
                else: q[t].rang(R, "rivets_peau_16" if l["pas"] < .66 else "rivets_peau_19" if l["pas"] < .9 else "rivets_peau_28")
    L = []
    for t in q: print("  bandes", t, ":", q[t].bilan()); L.append((t, q[t].objet("PEAU_JOINTS_" + t)))
    return L


def _morceaux(P, g):
    s = np.split(np.arange(len(P)), np.nonzero(np.diff(g.astype(int)))[0] + 1); return [P[i] for i in s if len(i) > 2 and g[i[0]]]


def cache(P):
    """points de la peau que l'aile, les karmans ou l'arete dorsale recouvrent : aucune bande n'y passe."""
    t = np.abs(np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2]))); a = P[:, 2]; y = P[:, 1]; bas = np.interp(-a, [123.6, 128.0, 134.0, 150.0, 175.0, 196.0, 215.0, 233.0], [-19.5, -13.0, -10.3, -8.6, -8.4, -10.0, -15.0, -21.0]); ve = np.interp(-a, [123.6, 128.0, 140.0, 175.0, 215.0, 233.0], [22.0, 20.5, 16.8, 15.0, 15.5, 17.0]); return (a < -123.6) & (a > -233.0) & (y < bas) & (np.abs(P[:, 0]) > ve)


def pieces():
    L = []; d = lambda'''),
('''    t = c * np''', '''    t = c * np''') if False else ('''            o = panneau_peau("PEAU_%s_%s" % (t, c), t, c); d(o, o.name,''', '''            o = panneau_peau("PEAU_%s_%s" % (t, c), t, c); PX.append(o); d(o, o.name,'''),
('''    for t in ("AV", "MI", "AR"):
        for c in "GDV":
''', '''    PX = []
    for t in ("AV", "MI", "AR"):
        for c in "GDV":
'''),
('''NOM[c][1], atlas=TR[t][1], niv=5)
    k, C = F.contour("panneau_droit", -JEU_DROIT); o = T.tole("PEAU_PANNEAU_DROIT", k, C, d0=-.055, maille=(2.0, 3.4), biseau=.015); reduit_dos(o); d(''', '''NOM[c][1], atlas=TR[t][1], niv=5, part1=.7, part2=.4, part3=.2, garde=1)
    for t, o in bandes(PX): d(o, o.name, "Joints entre tôles et rangs de rivets fraisés, noyés sous la peinture, tronçon %s" % TR[t][0], "[R] pas des rivets et places des joints ; [M] deux joints transversaux visibles", (0, 0, 0), atlas="H", niv=2)
    k, C = F.contour("panneau_droit", -JEU_DROIT); o = MP.plaque("PEAU_PANNEAU_DROIT", k, C); reduit_dos(o); d('''),
('''    d(vis_panneau_droit(), "PEAU_VIS_PANNEAU", "Trente-deux vis fraisées du panneau de droite", "[M]", (-34, 0, 0), atlas="A", niv=1, densite=1.3, ouvert=1)
''', '''    d(vis_panneau_droit(o), "PEAU_VIS_PANNEAU", "Trente-deux vis fraisées en acier du panneau de droite", "[M] N961PG", (-34, 0, 0), atlas="U", niv=2)
'''),
]
