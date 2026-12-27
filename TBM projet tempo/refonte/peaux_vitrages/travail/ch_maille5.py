L = [("""        E = k.de_theta(encoche); poly = np.r_[E, [[E[-1, 0], E[-1, 1] + 9], [E[0, 0], E[0, 1] + 9]]]; bon""", """        E = k.de_theta(encoche); poly = np.r_[E, [[E[-1, 0], E[-1, 1] + 9], [E[0, 0], E[0, 1] + 9]]]; RE = T.decale(E, .40, False); RE = RE if not T.dedans(RE, poly).any() else T.decale(E, -.40, False); RE = T.au_long(RE, np.linspace(0, T.longueur(RE, False)[-1], max(3, round(T.longueur(RE, False)[-1] / 1.0)))[1:-1], False); bon"""),
("""(T.distance(UA, E, False) > np.where(lim, .30, .55)); o = np.arange(len(E)) + tot; ED.append(np.stack([o[:-1], o[1:]], 1)); PT.append(E); tot += len(E); cont.append(o)""", """(T.distance(UA, E, False) > np.where(lim, .30, 1.0)); o = np.arange(len(E)) + tot; ED.append(np.stack([o[:-1], o[1:]], 1)); PT.append(E); tot += len(E); cont.append(o); iE = tot; PT.append(RE); tot += len(RE)"""),
("""cel &= (~T.dedans(cen, poly) & (T.distance(cen, E, False) > .35)).reshape(cel.shape)""", """cel &= (~T.dedans(cen, poly) & (T.distance(cen, E, False) > .70)).reshape(cel.shape)"""),
("""        ra = anneau[I]; d1""", """        if encoche is not None: anneau[iE:iE + len(RE)] = True
        ra = anneau[I]; d1"""),
("""gar[z[d < .22]] = False""", """gar[z[d < .30]] = False"""),
("""    B = [(cont[i], H[i], 1 if any""", """    B = [(cont[i], H[i], 1 if any"""),
]
open_ = '''

def plaque(nom, k, C, tr="AV", cote="D", fin="fuselage_ext", fin_dos="primaire_vert", ep=.055, dos=True):
    """tole posee dans une ouverture (panneau visse) : memes rangs que la peau autour, contour exact, bord arrondi. C : contour ferme (u, a) dans la carte k."""
    _, a, _, _, _ = _bande_grille(tr, cote); q = np.nonzero((a.max(0) > C[:, 1].min() - 4) & (a.min(0) < C[:, 1].max() + 4))[0]; s = slice(q[0], q[-1] + 1); th, a, SP, ga, dr = _bande_grille(tr, cote); H = T.direct(_dense(C, 1.2)); TA, UA, Fq, cont, nid, rang = _assemble(k, th[:, s], a[:, s], SP[:, s.start:s.stop - 1], None, None, [], domaine=T.decale(H, -BISEAU))
    return _objet(nom, k, TA, UA, Fq, [(cont[0], H, -1 if dos else 0, True)], fin, fin_dos, dos, ep)
'''
