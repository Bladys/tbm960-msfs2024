def pieces():
    _DEC[0] = 0; L = []; M = np.diag([-1.0, 1, 1, 1]); reg = {}

    def d(p, nom, os_, lib, ref, ecl, **k):
        r = reg.get(id(p)); L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ecl, atlas=k.pop("atlas", "Q"), **k))
        if r and L[-1]["atlas"] == "Q": L[-1]["p"] = champ(p, nom, r)

    def f(g, *a):
        """construit une pièce et retient les normales exactes que sa fonction a notées."""
        _NOR.clear(); q = g(*a); reg[id(q[0] if isinstance(q, tuple) else q)] = list(_NOR); garde.append(q); return q

    def deux(g, nom, os_, lib, ref, ecl, **k):
        """pièce gauche, puis son miroir : dans nom, os_ et lib, {} devient G ou D, ou gauche ou droit ou droite."""
        for c, s in (("G", 1), ("D", -1)):
            q = g
            if s < 0: q = miroir(g) if getattr(g, "sens", False) else g.T(M); garde.append(q); reg[id(q)] = [(P * MIR, N * MIR) for P, N in reg.get(id(g), [])]
            d(q, nom.format(c), os_.format(c), lib.format(*(("gauche", "gauche") if s > 0 else ("droit", "droite"))), ref, (ecl[0] * s, ecl[1], ecl[2]), **k)
    garde = []
    # dérive et direction
    dv, ad = f(derive), f(arete_dorsale); d(dv, "QUEUE_DERIVE", "FUSELAGE", "Dérive : partie fixe, avec le creux où tourne le nez de la gouverne de direction", "[M] [R]", (0, 12, 0), niv=5)
    d(f(boudin_derive), "QUEUE_BOUDIN_DERIVE", "FUSELAGE", "Boudin de dégivrage de la dérive : il gonfle pour casser la glace", "[M] relief .06 [R]", (0, 14, 10), niv=5)
    d(f(saumon), "QUEUE_SAUMON", "FUSELAGE", "Saumon de dérive, devant la corne de la direction", "[M] [P]", (0, 20, 4), niv=5)
    d(ad, "QUEUE_ARETE_DORSALE", "FUSELAGE", "Arête dorsale : raccorde le toit au bord d'attaque de la dérive", "[M] [P]", (0, 10, 12), niv=5)
    dr = f(direction); d(dr, "QUEUE_DIRECTION_GOUVERNE", "QUEUE_DIRECTION", "Gouverne de direction, avec sa corne d'équilibrage en haut", "[M] [R]", (0, 12, -20), niv=5)
    d(f(tab_direction), "QUEUE_TAB_DIRECTION", "QUEUE_TAB_DIR", "Tab de direction : compense l'effort au palonnier", "[M] [P]", (0, 12, -28), niv=5)
    d(perditance(sur_derive(102.8, -396.4, 0, -1), nor_derive(102.8, -396.4, -1), (0, -.087, -1)), "QUEUE_PERDITANCE_DIRECTION", "QUEUE_DIRECTION", "Déperditeur statique de la direction, à droite du sommet : il évacue l'électricité de l'air", "[M] place, longueur [E] embase", (-6, 14, -26), niv=5)
    # plan horizontal, profondeurs, tabs
    deux(f(plan_fixe), "QUEUE_PLAN_{}", "FUSELAGE", "Plan horizontal {0}, partie fixe", "[M] [R]", (24, 2, 0), niv=5)
    deux(f(boudin_plan), "QUEUE_BOUDIN_PLAN_{}", "FUSELAGE", "Boudin de dégivrage du plan horizontal {0}", "[M] [R]", (24, 2, 10), niv=5)
    pr = f(profondeur); nd = [(P * MIR, N * MIR) for P, N in reg[id(pr)]]; d(pr, "QUEUE_PROFONDEUR_GAUCHE", "QUEUE_PROFONDEUR_G", "Gouverne de profondeur gauche, avec sa corne d'équilibrage", "[M] [R]", (24, 2, -16), niv=5); q = pr.T(M); garde.append(q); reg[id(q)] = nd; d(q, "QUEUE_PROFONDEUR_DROITE", "QUEUE_PROFONDEUR_D", "Gouverne de profondeur droite, avec sa corne d'équilibrage", "[M] [R]", (-24, 2, -16), niv=5)
    deux(f(boudin_corne), "QUEUE_BOUDIN_CORNE_{}", "QUEUE_PROFONDEUR_{}", "Petit boudin de dégivrage de la corne de profondeur {1}", "[M]", (28, 2, -10), niv=5)
    g = f(lambda: tab_profondeur() + guignols_tab()); nd = [(P * MIR, N * MIR) for P, N in reg[id(g)]]; d(g, "QUEUE_TAB_GAUCHE", "QUEUE_TAB_PROF_G", "Tab de profondeur gauche, avec ses deux guignols triangulaires", "[M] [E] charnière", (24, 2, -24), niv=5); q = g.T(M); garde.append(q); reg[id(q)] = nd; d(q, "QUEUE_TAB_DROITE", "QUEUE_TAB_PROF_D", "Tab de profondeur droit, avec ses deux guignols triangulaires", "[M] [E] charnière", (-24, 2, -24), niv=5)
    deux(guignol(), "QUEUE_GUIGNOL_{}", "QUEUE_PROFONDEUR_{}", "Carénage des biellettes du tab, sous la profondeur {1}, avec le vérin du tab", "[M] six photos [E] vérin", (24, -6, -16), niv=5)
    deux(biellettes_prof(), "QUEUE_BIELLETTES_{}", "QUEUE_BIELLES_PROF_{}", "Biellettes et traverse du tab de profondeur {0}, dans le carénage", "[E] : seuls les œils se voient au fond de la bouche", (24, -8, -20), niv=5)
    deux(perditance(sur_plan(95.1, -386.5, 1), nor_plan(95.1, -386.5, 1), (.054, 0, -1)), "QUEUE_PERDITANCE_{}", "QUEUE_PROFONDEUR_{}", "Déperditeur statique de la corne de profondeur {1}", "[M] place, longueur [E] embase", (28, 8, -20), niv=5)
    # cône, emplantures, feu
    cn = f(cone); d(cn, "QUEUE_CONE", "FUSELAGE", "Cône de queue en composite, derrière le dernier cadre du fuselage", "[M]", (0, 0, -26), niv=5)
    cl = f(collet); deux(cl, "QUEUE_CONGE_{}", "FUSELAGE", "Congé d'emplanture {0} : carénage vissé entre le fuselage et le plan horizontal", "[M] [P]", (14, 0, 6), niv=5)
    q = joint_cone(1) + joint_cone(-1) + joint_pied() + bouchons_pied(); d(q + q.T(M), "QUEUE_JOINTS", "FUSELAGE", "Joints en caoutchouc noir : pied de dérive, cône contre le plan, obturateurs ronds", "[M] [P]", (0, 4, -6), niv=5)
    tb = tablier(); d(tb, "QUEUE_TABLIER", "FUSELAGE", "Tablier sous la gouverne de direction", "[M] longueur, hauteurs, largeur arrière [E] largeur avant", (0, 8, -8), niv=5)
    q, g, e = feu(); d(q, "QUEUE_FEU", "FUSELAGE", "Feu arrière blanc : grosse bague de métal, deux rangées de diodes et leur réflecteur", "[M] 960 vu de derrière [R] Ø 50 mm [E] profondeurs", (0, 0, -29), niv=5); d(e, "QUEUE_FEU_DIODES", "FUSELAGE", "Diodes du feu arrière : feu de position et éclats blancs", "[M] 960 vu de derrière", (0, 0, -29.5), niv=5, atlas="L"); d(g, "QUEUE_FEU_VERRE", "FUSELAGE", "Glace du feu arrière", "[P] [R] Ø 40 mm", (0, 0, -30), niv=5, atlas="V")
    # dessous, antennes, ferrures
    ql = f(quille); deux(ql, "QUEUE_QUILLE_{}", "FUSELAGE", "Quille ventrale {1}, en deux parties : l'arrière se démonte avec la porte de visite", "[M] [R]", (8, -14, 0), niv=5)
    hv, vc, pu = vis_ventre(ql); q = f(ouies); r = reg[id(q)]; q = q + pu; garde.append(q); reg[id(q)] = r; d(q, "QUEUE_OUIES", "FUSELAGE", "Ouïes d'aération de la porte de visite arrière, entre les quilles, et trous de purge", "[M] vue arrière N2PD, redressée [E] 960", (0, -16, 0), niv=5)
    q, vn = antenne_nav(); d(q + q.T(M), "QUEUE_ANTENNES_NAV", "FUSELAGE", "Antennes NAV : deux lames de part et d'autre de la dérive", "[M] [P] N2PD, N980D", (0, 16, 8), niv=5)
    r, vg = detecteur_givre(); d(r, "QUEUE_DETECTEUR_GIVRE", "FUSELAGE", "Détecteur de givre, à droite de la dérive : sa sonde vibre et sent la glace", "[M] [P] [E] profil du mât", (-14, 12, 0), niv=5)
    hl, vl, gl = vis_longeron(); q, g = ferrures(); g = g + gl; d(q + g + g.T(M), "QUEUE_CHARNIERES", "FUSELAGE", "Charnières des gouvernes, trous du longeron du plan", "[E] formes, [M] places", (0, 5, -12), niv=5)
    # vis et rivets à fleur : décalcomanies ; rivets à tête ronde : en relief
    vd, vp = vis_boudins(); va, rv = vis_arete(ad, dv); vr, ht = vis_racine(tb, cl, cn); vq, hq = vis_direction(); hp = vis_profondeur()
    d(rv, "QUEUE_RIVETS_DERIVE", "FUSELAGE", "Rivets à tête ronde du pied de dérive", "[M] N14NX ; ouvert : base noyée dans la tôle", (0, 15, 9), niv=1, ouvert=1)
    d(decal(vd, va, vn, miroir(vn), vg, vc), "QUEUE_VIS_DERIVE", "FUSELAGE", "Vis de la dérive : boudin, arête dorsale, antennes NAV, détecteur de givre ; vis du dessous du cône", "[M] [P] N14NX", (0, 15, 9), niv=2, ouvert=1, atlas="U")
    deux(decal(vp, vl, vr), "QUEUE_VIS_PLAN_{}", "FUSELAGE", "Vis du plan horizontal {0} : boudin, longeron, congé d'emplanture, cône", "[M] [P] N14NX, N2PD", (20, 2, 8), niv=2, ouvert=1, atlas="U")
    d(vq, "QUEUE_VIS_DIRECTION", "QUEUE_DIRECTION", "Vis de la gouverne de direction : joint du haut, plaque de charnière, avant du tab", "[M] [P] N14NX, N961PG", (0, 12, -21), niv=2, ouvert=1, atlas="U")
    deux(hp, "QUEUE_VIS_PROFONDEUR_{}", "QUEUE_PROFONDEUR_{}", "Vis noyées dans la peinture de la profondeur {1} : fente du tab, corne, trappes rondes du dessous", "[M] [P] N2PD", (24, 2, -17), niv=2, ouvert=1, atlas="H")
    d(decal(hv, ht, miroir(ht), hl, miroir(hl)), "QUEUE_VIS_VENTRE", "FUSELAGE", "Vis noyées dans la peinture : porte de visite arrière, tablier, rivets du longeron du plan", "[M] [P]", (0, -17, 0), niv=2, ouvert=1, atlas="H")
    # joints de tôle, mastic, rangs de rivets affleurants
    t = toles(); t[("QUEUE_DIRECTION", "H")] = decal(t[("QUEUE_DIRECTION", "H")], hq); de = {"FUSELAGE": "de la partie fixe de l'empennage et de la porte de visite arrière", "QUEUE_DIRECTION": "de la gouverne de direction", "QUEUE_TAB_DIR": "du tab de direction", "QUEUE_PROFONDEUR_G": "de la profondeur gauche", "QUEUE_PROFONDEUR_D": "de la profondeur droite"}
    for (os_, l), q in t.items(): d(q, "QUEUE_TOLE" + ("_NOIRE" if l == "N" else "") + ("" if os_ == "FUSELAGE" else os_[5:]), os_, ("Joints noirs " if l == "N" else "Joints de tôle, mastic et rivets affleurants ") + de[os_], "[M] N14NX, N961PG, N2PD", (0, 0, 0), niv=2, ouvert=1, atlas=l)
    return L
