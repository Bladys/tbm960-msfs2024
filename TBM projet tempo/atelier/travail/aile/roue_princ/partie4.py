# ================================================================== 8. frein : pistons, vis, cales, temoins, raccords (repere du corps)
def pistons():
    q = revolution([(-1.118, 0), (-1.118, .52), (-1.092, .548), (-1.05, .548), (-1.05, 0)], 20, "inox", seuil=30); return somme([q.T(tra(*polaire(3.52, a))) for a in A_PISTONS])


def boulons_frein():
    """six tetes a douze pointes au fond de la cuvette, sur r 1,99 [O]"""
    q = revolution([(-1.056, 0), (-1.056, .25), (-1.012, .25), (-1.012, 0)], 12, "visserie") + etoile12(-1.02, -.875, .205, .172, "visserie", boucle(.085, 6)); q = q + paroi(boucle(.085, 6), -.875, boucle(.085, 6), -.94, "visserie", 30) + plan([boucle(.085, 6)], -.94, "visserie", 40)
    return somme([q.T(tra(*polaire(1.99, a)) @ rot("Z", a)) for a in A_BOULONS])


def cales():
    """cales d'acier contre la demi-fourche, chacune tenue par une vis [O] logement ; [E] forme"""
    q = Piece()
    for s in (-1, 1): q = q + boite(sorted((s * 1.685, s * 1.738)), (2.36, 3.42), (-.80, -.18), "acier_usine", .012) + bloc([(s * x, y) for x, y in ((1.70, 2.36), (2.36, 2.36), (2.52, 2.52), (2.52, 3.36), (1.70, 3.36))], -.238, -.178, .012, "acier_usine") + (revolution([(-.19, 0), (-.19, .20), (-.15, .20), (-.15, 0)], 12, "visserie") + six_pans(.28, .13, fin="visserie", z0=-.155)).T(tra(s * 2.11, 3.0))
    return q


def temoins():
    """tiges temoins d'usure, au milieu de leurs bossages [O]"""
    q = revolution([(-.32, 0), (-.32, .20), (-.285, .21), (-.255, .20), (-.255, .10), (-.085, .10), (-.065, .08), (-.065, 0)], 12, "inox", seuil=30); return somme([q.T(tra(s * 4.155, .77)) for s in (-1, 1)])


PORT_AV, PORT_AR = [repere(np.array([s * PORT[0], PORT[1], PORT[2]]), (s * AXE_PORT[0], AXE_PORT[1], 0), (0, 0, 1)) for s in (-1, 1)]
R_FREIN = np.array([-(float(G.RACCORD_FREIN[2]) - AE), float(G.RACCORD_FREIN[1]) - YE, float(G.RACCORD_FREIN[0]) - X_FREIN])      # bout du flexible de la jambe, repere du corps
HAUT = R_FREIN[1] > 3.4                                    # vrai quand le raccord est a sa place de la photo b (h 4,15) ; faux avec la cote actuelle (h 1,3), trop basse


def purgeur():
    """vis de purge au raccord arriere, capuchon de caoutchouc noir"""
    q = six_pans(.62, .20, fin="inox", z0=.0, deux_faces=True) + revolution([(.18, 0), (.18, .20), (.30, .17), (.36, .125), (.60, .115), (.60, 0)], 12, "inox", seuil=30)
    return (q + revolution([(.48, 0), (.48, .175), (.54, .185), (.86, .165), (.95, .11), (.97, 0)], 14, "caoutchouc_noir", seuil=50) + tore(.40, .155, .035, 14, 5, "caoutchouc_noir")).T(PORT_AR)


def bouchon_hydr(): return revolution([(-.02, 0), (-.02, .30), (.05, .30), (.07, .28), (.07, 0)], 16, "inox") + six_pans(.44, .20, fin="inox", z0=.06)


def bouchons_frein():
    """bouchons des canaux perces : un au pied de chaque lobe bas [E]"""
    q = Piece() if HAUT else bouchon_hydr().T(PORT_AV); b = revolution([(-.05, 0), (-.05, .19), (.045, .19), (.06, .175), (.06, .10)], 12, "inox") + paroi(boucle(.10, 6), .06, boucle(.10, 6), .0, "inox", 40) + plan([boucle(.10, 6)], .0, "inox", 50)
    b = revolution([(-.05, 0), (-.05, .19), (.045, .19), (.06, .175), (.06, 0)], 12, "inox") + six_pans(.24, .075, fin="visserie", z0=.045); return q + somme([b.T(repere((s * 1.0, -4.15, -.58), (0, -1, 0), (0, 0, 1))) for s in (-1, 1)])


def coude_frein():
    """Coude bleu : du raccord avant du corps jusqu'au bout du flexible, que la jambe amene par le haut [P] photo b (couleur, place) ; [E] detail"""
    b, R = "silicone_bleu", R_FREIN
    if HAUT: p0 = PORT_AV[:3, 3]; d = PORT_AV[:3, 2]; c = np.array([R[0], R[1] - .46, R[2]]); M = PORT_AV; Q = coude([p0 - d * .05, p0 + d * .30, c, R], [.25, .22])
    else: p0 = np.array([R[0] + .30, R[1] - .40, R[2]]); d = np.array([-1.0, 0, 0]); c = np.array([R[0], R[1] - .40, R[2]]); M = repere(p0, d, (0, 0, 1)); Q = coude([p0 - d * .05, c, R], [.20])
    up = norme(R - c); q = balaye(np.array(Q), .185, 12, b) + six_pans(.60, .17, fin=b, z0=.0, deux_faces=True).T(M) + revolution([(-.03, 0), (-.03, .32), (.02, .32), (.02, 0)], 16, "inox").T(M)
    return q + six_pans(.52, .15, fin=b, z0=-.20, deux_faces=True).T(repere(R, up, (0, 0, 1))) + revolution([(-.07, 0), (-.07, .205), (.10, .205), (.10, 0)], 14, b).T(repere(R, up, (0, 0, 1)))


# ================================================================== 9. essieu cote fuselage : roulements, arret, ecrou, bouchon ; valve
def roulement_int(): return revolution([(-2.275, .772), (-2.275, .94), (-2.25, .95), (-2.25, 1.285), (-2.10, 1.268), (-2.09, 1.18), (-1.97, 1.18), (-1.97, .772)], 24, None, ferme=True, fins=["feutre", "acier_sombre", "acier_sombre", "acier_usine", "acier_usine", "acier_poli", "acier_poli", "acier_poli"], seuil=30)
def roulement_ext(): return revolution([(1.42, .772), (1.42, 1.18), (1.55, 1.285), (1.80, 1.31), (1.80, .772)], 24, None, ferme=True, fins=["acier_poli", "acier_usine", "acier_usine", "feutre", "acier_poli"], seuil=30)


def arret():
    """anneau d'arret a trois oreilles percees, au bout du moyeu [P] photo b"""
    C = []
    for t in (46, 166, 286): C += [polaire(1.48, t - 60 + d) for d in np.linspace(9, 51, 7)] + tourne2([(1.50, -.17), (1.66, -.17), (1.80, -.12), (1.86, 0), (1.80, .12), (1.66, .17), (1.50, .17)], t)
    return extrusion(C, -2.475, -2.425, [boucle(1.27, 32)] + [boucle(.06, 8, *polaire(1.68, t)) for t in (46, 166, 286)], "inox", "inox")


def ecrou_essieu():
    """ecrou crenele d'essieu : quatorze creneaux, tranche avant claire [P] photo b ; [E] nombre de creneaux"""
    v = "acier_usine"; q = revolution([(-2.30, .757), (-2.30, 1.085), (-2.33, 1.11), (-2.66, 1.11), (-2.66, .757)], 28, v, ferme=True, seuil=30) + revolution([(-2.298, .775), (-2.298, 1.20), (-2.286, 1.20), (-2.286, .775)], 28, "inox", ferme=True); n = 14
    for k in range(n):
        a = 360 / n * k; d = (360 / n - 7.5) / 2; A = [polaire(1.11, a + x) for x in (-d, 0, d)]; Ac = [polaire(1.085, a + x) for x in (-d, 0, d)]; B = [polaire(.757, a + x) for x in (d * 1.0, 0, -d * 1.0)]
        q = q + Piece().ajoute([(*p, z) for z, L in ((-2.64, A + B), (-2.905, A + B), (-2.93, Ac + B)) for p in L], [(i + 6 * h, (i + 1) % 6 + 6 * h, (i + 1) % 6 + 6 * h + 6, i + 6 * h + 6) for h in (0, 1) for i in range(6)] + [(12, 13, 16, 17), (13, 14, 15, 16)] + [(1, 0, 5, 4), (2, 1, 4, 3)],
                               [[(k + .3 * i, .3 * h), (k + .3 * i + .3, .3 * h), (k + .3 * i + .3, .3 * h + .28), (k + .3 * i, .3 * h + .28)] for h in (0, 1) for i in range(6)] + [[(9 + p[0], p[1]) for p in L] for L in ((Ac[0], Ac[1], B[1], B[2]), (Ac[1], Ac[2], B[0], B[1]), (A[1], A[0], B[2], B[1]), (A[2], A[1], B[1], B[0]))], v)
    return q


def bouchon():
    """bouchon blanc du bout d'essieu, 1,5 in, avec son cercle central [P] photo b"""
    return revolution([(-2.55, 0), (-2.55, .40), (-2.60, .425), (-2.836, .425), (-2.836, .72), (-2.856, .742), (-3.13, .742), (-3.18, .70), (-3.18, .42), (-3.145, .395), (-3.145, 0)], 32, "plastique_blanc", seuil=30)


def valve():
    """valve de gonflage au travers du voile, embase a six pans et bouchon jaune [P] photo b"""
    q = revolution([(-.02, 0), (-.02, .25), (.03, .25), (.05, .23), (.05, 0)], 16, "caoutchouc_noir") + six_pans(.40, .14, fin="laiton_valve", z0=.045) + tige(.17, .52, .125, 10, "bronze", .01)
    return q + revolution([(.40, 0), (.40, .165), (.44, .175), (1.02, .160), (1.10, .10), (1.11, 0)], 14, "jaune_vif", seuil=40)


def securite():
    """bouchon a disque de rupture, cuivre, sur le meme voile [P] photo b"""
    return revolution([(-.02, 0), (-.02, .27), (.03, .27), (.03, 0)], 14, "cuivre") + six_pans(.46, .15, fin="bronze", z0=.02) + revolution([(.16, 0), (.16, .15), (.22, .13), (.235, .08), (.235, 0)], 12, "cuivre", seuil=50)


def sur_voile(r, t): return tra(*polaire(r, t), ZF) @ np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.0]])


# ================================================================== 10. repere rouge de glissement, a cheval sur la levre et le pneu
PHI_REPERE = 5.5                                          # angle horaire vu du fuselage [P] photo b
LEVRE = [(2.45, 3.89), (2.54, 4.02), (2.72, 4.32), (2.875, 4.63), (2.93, 4.74), (2.93, 4.84), (2.885, 4.88), (2.78, 4.88)]
def repere_jante(): return bande(LEVRE, .50, 1.20, PHI_REPERE, 1.10, "rouge_vif").T(FACE[-1])
def repere_pneu(): return bande([(w_flanc(r) - ZR, r) for r in (4.96, 5.05, 5.4, 5.85, 6.3)], .02, .62, PHI_REPERE, 1.10, "rouge_vif").T(FACE[-1])


# ================================================================== 11. liste des pieces
def pieces():
    L_ = []

    def a(nom, p, g, T, libelle, ref, dx, **k):
        ang = getattr(p, "angle", k.pop("angle", 35.0)); lettres = k.pop("lettres", False)
        if not hasattr(p, "data"):
            p = p.T(T); p.angle = ang
            if lettres: p = objet(p, "ROUEP_" + nom, recalcul=False); k["ouvert"] = 1
        L_.append(dict(p=p, nom="ROUEP_" + nom, os_=g, libelle=libelle, ref=ref, eclate=dx if isinstance(dx, tuple) else (dx, 0, 0), atlas="J", **k))
    R, C = "ROUE", "COULISSE"
    a("PNEU", pneu(), R, ROUE, "Pneu 18 x 5.5 à dix plis, sans chambre : cinq nervures, quatre rainures", "[M] profil des cotes ; [P] rainures relevées sur la photo Daher b ; [E] cavité", -9, densite=.9)
    a("LETTRES_PNEU", somme([lettres_pneu(1), lettres_pneu(-1)]), R, ROUE, "Inscriptions moulées des deux flancs du pneu : marque, taille, nombre de plis", "[P] photo Daher b, côté fuselage ; [E] petit texte, et côté extérieur", -9, lettres=True, angle=60.0, niv=1)
    a("JANTE_INT", jante_int(), R, JANTE, "Demi-jante côté fuselage, à lèvre polie : elle porte la valve", "[O] Parker AWBPC0001 40-489, vue redressée ; [P] photo Daher b", -15, densite=1.1)
    a("JANTE_EXT", jante_ext(), R, JANTE, "Demi-jante côté frein : sa couronne à dix-huit tenons entraîne le disque", "[O] Parker AWBPC0001 40-489, vue redressée", -4, densite=1.1)
    a("TIRANTS", tirants(), R, JANTE, "Six tirants qui serrent les deux demi-jantes, écrous dorés côté fuselage", "[O] cercle de 6,0 in ; [P] photo Daher b", -18)
    a("CLAVETTES", cles(), R, JANTE, "Dix-huit clés d'acier des tenons : elles poussent les languettes du disque", "[O] pas de 40 degrés ; [P] N101NX ; [E] épaisseur", -2)
    v, f = vis_cles(); a("VIS_CLAVETTES", v, R, JANTE, "Vis des clés, têtes percées pour le fil à freiner", "[P] N101NX ; [E] taille", -2, niv=1)
    a("FIL_FREIN", f, R, JANTE, "Fil à freiner des vis de clés", "[P] N101NX ; [E] trajet", -2, niv=1, angle=100.0)
    a("VALVE", valve(), R, JANTE @ sur_voile(3.0, 225), "Valve de gonflage et son bouchon jaune, côté fuselage", "[P] photo Daher b", -19)
    a("SECURITE", securite(), R, JANTE @ sur_voile(3.05, 211), "Bouchon de sécurité : son disque de cuivre se rompt si la pression monte trop", "[P] photo Daher b", -19)
    a("REPERE_JANTE", repere_jante(), R, ROUE, "Repère rouge de glissement, partie peinte sur la lèvre de la jante", "[P] photo Daher b", -15, angle=50.0, niv=1)
    a("REPERE_PNEU", repere_pneu(), R, ROUE, "Repère rouge de glissement, partie peinte sur le pneu : les deux doivent rester en face", "[P] photo Daher b", -9, angle=50.0, niv=1)
    a("ROULEMENT_INT", roulement_int(), R, ROUE, "Roulement conique côté fuselage et son joint de feutre", "[O] alésage Parker ; [E] intérieur", -21)
    a("ROULEMENT_EXT", roulement_ext(), R, ROUE, "Roulement conique côté frein et son joint de feutre", "[O] alésage Parker ; [E] intérieur", 0)
    a("ARRET", arret(), R, JANTE, "Anneau d'arrêt à trois oreilles : il retient le joint du roulement", "[P] photo Daher b ; [E] fixé au moyeu", -23)
    a("ECROU", ecrou_essieu(), C, ROUE, "Écrou crénelé de l'essieu et sa rondelle", "[P] photo Daher b ; [E] nombre de créneaux", -26)
    a("BOUCHON", bouchon(), C, ROUE, "Bouchon blanc du bout d'essieu", "[P] photo Daher b", -29)
    a("DISQUE", disque(), R, JANTE, "Disque de frein : neuf languettes prises dans la couronne, neuf fentes de dilatation", "[O] Parker 159-02700", 5)
    a("PLATEAU", plateau(), C, ROUE @ rot("Z", -14.0), "Plateau de réaction et tube de couple, boulonnés au corps du frein", "[O] Parker 30-311 ; [E] forme du tube", 3)
    a("GARNITURES", garnitures(), C, ROUE, "Trente-deux garnitures, seize de chaque côté du disque", "[O] Parker 30-311", 7)
    a("PRESSION", pression(), C, ROUE, "Plateau de pression : les pistons le poussent contre le disque", "[O] Parker 30-311", 9)
    a("FREIN_CORPS", p_corps(), C, None, "Corps du frein, fonderie ouverte en haut pour laisser passer la demi-fourche", "[O] Parker 30-311, vue redressée ; [E] fonds cachés", 13, densite=1.15)
    a("PISTONS", pistons(), C, FREIN, "Six pistons du frein, chacun avec son isolant", "[O] diamètre 1,12 in sur un rayon de 3,52 in", 11)
    a("BOULONS_FREIN", boulons_frein(), C, FREIN, "Six vis qui assemblent le corps, le tube de couple et la bride de l'essieu", "[O] places ; [E] têtes", 17)
    a("CALES", cales(), C, FREIN, "Cales d'acier entre le frein et la demi-fourche", "[O] logements ; [E] forme", (13, 4, 0), niv=1)
    a("TEMOINS", temoins(), C, FREIN, "Deux tiges témoins de l'usure des garnitures", "[O] places ; [E] forme", 16, niv=1)
    a("PURGEUR", purgeur(), C, FREIN, "Vis de purge du frein et son capuchon noir", "[O] place du raccord ; [E] forme et côté", (13, 5, -3))
    a("BOUCHONS_FREIN", bouchons_frein(), C, FREIN, "Bouchons des canaux percés dans le corps", "[E]", (13, -4, 0), niv=1)
    a("COUDE", coude_frein(), C, FREIN, "Coude bleu : le flexible de frein de la jambe s'y visse", "[P] photo Daher b : couleur et place ; [E] détail", (13, 5, 4))
    return L_


# ================================================================== 12. etiquettes
def _d(nom, sur, M, o, n, x, l, h, libelle, ref, **k): return dict(nom=nom, sur=sur, o=tuple(float(v) for v in (M @ np.array([*o, 1.0]))[:3]), n=tuple(float(v) for v in M[:3, :3] @ norme(np.array(n, float))), x=tuple(float(v) for v in M[:3, :3] @ norme(np.array(x, float))), l=l, h=h, forme="rect", libelle=libelle, ref=ref, **k)


T_ETIQ = 14.0; _c, _s = math.cos(T_ETIQ * RAD), math.sin(T_ETIQ * RAD)
DECORS = [
    _d("roue_compteur_disque", "ROUEP_FREIN_CORPS", FREIN, (-3.355, .535, 0), (0, 0, 1), (0, 1, 0), 2.45, .53, "Plaque à cases : on y poinçonne chaque changement de disque", "[O] Parker 30-311 ; [E] côté avant", plat="mediane"),
    _d("roue_etiquette_parker", "ROUEP_JANTE_INT", ROUE, (3.705 * _c, 3.705 * _s, -1.955), (-.866 * _c, -.866 * _s, -.5), (_s, -_c, 0), 2.62, .52, "Étiquette noire du fabricant de la jante", "[P] photo Daher b : place et taille ; [E] texte"),
]
