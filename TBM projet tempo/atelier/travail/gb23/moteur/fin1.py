def pieces():
    L = []

    def a(p, nom, libelle, ref, ecl, os_="MOTEUR", E=ME, **k):
        if isinstance(p, Piece): s = getattr(p, "sens", False); p = p.T(E) if E is not None else p; p.sens = s or k.get("ouvert", 0) == 1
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
    return L
