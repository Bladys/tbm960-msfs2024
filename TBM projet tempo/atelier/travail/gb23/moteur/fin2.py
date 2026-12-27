DENSITE = dict(CARTER=.85, CYLINDRE=.5, PLATINE=.7, BERCEAU=.5, PLOTS=.6, VENTILO=.6, CLOCHE=.8, VOLUTE=.9, ALTERNATEUR=.9, BOITIER_AR=.9, REDRESSEUR=.75, EQUERRE=.8, RESERVOIR=1.15, POT=1.1, LANCEUR=1.3, CULBUTEURS=1.4, COMMANDES=1.4, BOUCHON_RESERVOIR=1.5, BOUCHON_HUILE=1.5,
    BOUCHONS_CARTER=1.4, POIGNEE_LANCEUR=1.4, FILTRE_GAZOLE=1.3, INJECTION=1.3, ANNEAU=1.4, CONTACTEUR=1.3, BARRE_MASSE=1.3, DEMARREUR=1.15, VIS=1.3, COLLIERS=1.3)      # texture : plus de pixels aux petites pièces regardées de près, moins aux grandes surfaces unies ou cachées


def pieces():
    L = []

    def a(p, nom, libelle, ref, ecl, os_="MOTEUR", E=ME, angle=50.0, **k):
        if isinstance(p, Piece): s = getattr(p, "sens", False); p = p.T(E) if E is not None else p; p.sens = s or k.get("ouvert", 0) == 1; p.angle = angle
        L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas="N", **k))
    O = dict(ouvert=1)                                                            # faces cachées contre la pièce voisine laissées ouvertes : économie de triangles
    a(carter(), "MOT_CARTER", "Carter moteur en aluminium moulé : porte le vilebrequin et l'huile, posé par ses quatre pieds", "[M] [P] [E]", (0, 0, 0), **O)
    a(bouchons_carter(), "MOT_BOUCHONS_CARTER", "Bouchons de vidange d'huile et jauge de niveau", "[M] [E]", (0, -3, 0), **O)
    a(volute(), "MOT_VOLUTE", "Volute du ventilateur : guide l'air frais du volant vers les ailettes du cylindre", "[M] [P]", (0, 0, 8), **O)
    a(ventilateur(), "MOT_VENTILO", "Volant moteur à aubes : ventilateur de refroidissement entraîné par le vilebrequin", "[M] [E]", (0, 0, 12), os_="VENTILO", **O)
    a(lanceur(), "MOT_LANCEUR", "Lanceur à rappel : capot percé de fentes par où entre l'air de refroidissement", "[M] [P]", (0, 0, 18), **O)
    a(poignee(), "MOT_POIGNEE_LANCEUR", "Poignée en T et corde du lanceur : démarrage à la main de secours", "[M] [P]", (-6, 0, 22), **O)
    a(reservoir(), "MOT_RESERVOIR", "Réservoir de gazole de 4,3 litres en polyéthylène noir", "[M] [P]", (0, 12, 6), E=None)
    a(pattes_reservoir(), "MOT_PATTES_RESERVOIR", "Pattes du réservoir et leurs rondelles de caoutchouc", "[M] [P]", (0, 11, 4), **O)
    a(bouchon(), "MOT_BOUCHON_RESERVOIR", "Bouchon cranté du réservoir de gazole", "[M] [P]", (0, 18, 6), **O)
    a(filtre_air(), "MOT_FILTRE_AIR", "Filtre à air : embase d'aluminium et couvercle à molette", "[M] [P]", (-14, 4, 0), **O)
    a(pot(), "MOT_POT", "Protège-pot nervuré, collecteur et sortie d'échappement du moteur", "[M] [P] [E]", (14, 4, 0), **O)
    a(culbuteurs(), "MOT_CULBUTEURS", "Couvre-culbuteurs et plaque du reniflard", "[M] [P]", (0, 10, 0), **O)
    a(bouchon_huile(), "MOT_BOUCHON_HUILE", "Bouchon orange de remplissage d'huile", "[P]", (0, 13, 0), **O)
    a(cylindre(), "MOT_CYLINDRE", "Cylindre à ailettes, culasse et tôle de guidage d'air", "[M] [E]", (0, 5, 0))
    a(injection(), "MOT_INJECTION", "Pompe d'injection, tuyau d'acier haute pression et porte-injecteur", "[P] [E]", (-3, 9, 2), **O)
    a(filtre_gazole(), "MOT_FILTRE_GAZOLE", "Filtre à gazole entre le réservoir et la pompe", "[M] [P]", (-9, 0, 6), **O)
    a(durites(), "MOT_DURITES", "Durites de gazole : réservoir vers filtre, filtre vers pompe, retour de l'injecteur vers le réservoir", "[P] [E]", (-6, 2, 8), **O)
    a(colliers(), "MOT_COLLIERS", "Colliers à vis des durites de gazole", "[P]", (-6, 3, 8), niv=2, **O)
    a(commandes(), "MOT_COMMANDES", "Plaque des commandes : levier de régime et électro-aimant d'arrêt du moteur", "[M] [E]", (-10, 0, 0), **O)
    a(demarreur(), "MOT_DEMARREUR", "Démarreur électrique 24 V et son solénoïde", "[M] [E]", (10, 0, -4), **O)
    a(anneau(), "MOT_ANNEAU", "Anneau de levage du moteur", "[M] [P]", (0, 14, 0))
    a(visserie(), "MOT_VIS", "Visserie du moteur", "[M] [P] [E]", (0, 0, 24), niv=1, **O)
    H = dict(E=None)
    a(cloche(), "MOT_CLOCHE", "Cloche d'accouplement ajourée entre le moteur et l'alternateur", "[M] plan [E]", (0, 0, -4), **H, **O)
    a(alternateur(), "MOT_ALTERNATEUR", "Alternateur 400 Hz AB100 : profilé d'aluminium à ailettes, plaque, boîte à bornes et pied", "[P] [M] plan [E]", (0, 0, -9), angle=35.0, **H, **O)
    a(boitier(), "MOT_BOITIER_AR", "Boîte grise des raccordements de l'alternateur, avec sa fente à barrette", "[P] [M] plan", (0, 0, -14), **H, **O)
    a(berceau(), "MOT_BERCEAU", "Berceau arrière : porte le pied de l'alternateur", "[E]", (0, -4, -6), os_="CHARIOT", **H)
    a(platine(), "MOT_PLATINE", "Platine d'acier qui porte le moteur sur les traverses du châssis", "[M]", (0, -5, 0), os_="CHARIOT", **H)
    a(plots(), "MOT_PLOTS", "Cales et silentblocs de caoutchouc : isolent le châssis des vibrations", "[M] [E]", (0, -3, 0), os_="CHARIOT", **H, **O)
    a(visserie_platine(), "MOT_VIS_PLATINE", "Boulons de la platine sur les traverses, du berceau et du pied de l'alternateur", "[E]", (0, -2, 0), os_="CHARIOT", niv=1, **H, **O)
    a(echappement(), "MOT_ECHAPPEMENT", "Tube d'échappement en inox : conduit les gaz du pot sous la platine ; collier et bride", "[E]", (12, -4, 0), **H, **O)
    a(ecran(), "MOT_ECRAN", "Écran thermique : protège le démarreur et son câble de la chaleur du tube", "[E]", (15, 0, 0), **H, **O)
    a(equerre(), "MOT_EQUERRE", "Équerre d'équipement vissée sur la boîte grise", "[M] plan [E]", (0, 5, -15), **H, **O)
    a(redresseur(), "MOT_REDRESSEUR", "Pont redresseur sur son radiateur : change le courant alternatif en 28 V continu", "[E]", (0, 0, -20), **H, **O)
    a(contacteur(), "MOT_CONTACTEUR", "Contacteur de batterie : coupe le circuit du démarreur", "[E]", (0, 9, -15), **H, **O)
    a(barre_masse(), "MOT_BARRE_MASSE", "Barre de masse : réunit la batterie, le redresseur et le bloc moteur", "[E]", (5, 9, -15), **H, **O)
    a(regulateur(), "MOT_REGULATEUR", "Régulateur de tension RS525 et son câble vers la boîte à bornes de l'alternateur", "[R] modèle [E] place", (-6, 6, -9), **H, **O)
    LIB = {"CABLE_PLUS": "Câble rouge : de la batterie au contacteur", "CABLE_DEMARREUR": "Câble rouge : du contacteur au solénoïde du démarreur ; deux brides sur l'alternateur", "CABLE_MOINS": "Câble noir : de la batterie à la barre de masse", "CABLE_MASSE": "Câble noir : de la barre de masse au bloc moteur",
        "GAINE_ALTERNATIF": "Gaine du courant 115/200 V 400 Hz, de l'alternateur au pupitre", "GAINE_COMMANDE": "Gaine du 28 V et de la commande, de l'alternateur au pupitre", "CABLES_REDRESSEUR": "Câbles du redresseur : arrivée alternative, départ 28 V vers le contacteur, retour de masse", "CABLE_THERMOSTAT": "Câble du thermocontact de culasse : arrête le moteur s'il chauffe trop", "CABLE_ARRET": "Câble de l'électro-aimant d'arrêt du moteur"}
    for k, (g, p) in faisceaux().items(): a(p, "MOT_" + k, LIB[k], "[E]", (0, 7, -12) if "GAINE" not in k else (-3, 5, -10), os_=g, angle=55.0, **H, **O)
    f = _champ_reservoir(); q = [(85, 315.5), (107, 315.5), (129, 315.5), (129, 337.5), (129, 359.5), (107, 359.5), (85, 359.5), (85, 337.5), (85, 315.5)]; P = _lance(f, [(x, y, 112) for x, y in q], [(0, 0, 1)] * len(q))      # carré gravé sur la face avant du réservoir
    c = np.array([(-17, 435.4, 44), (-20, 435.4, 34), (-19.5, 435.4, 24), (-15.5, 435.4, 14.5), (-8, 435.4, 8.6), (0, 435.4, 6.6), (6, 435.4, 7.4)], float)      # bord du creux autour du bouchon d'huile (photo du dessus)
    LIGNES[:] = [dict(genre="joint", largeur=e, P=[tuple(float(v) for v in (ME @ np.r_[p * m, 1])[:3]) for p in Q]) for e, Q in ((.05, P), (.06, c))]
    for d in L: d["densite"] = DENSITE.get(d["nom"][4:], 1.0)
    return L
