def champ(p, nom, reg, angle=35.0, ecart=16.0, tol=2e-3):
    """objet Blender aux normales exactes : en chaque coin, une face de peau prend celle de sa surface ; les autres gardent la moyenne pondérée. Les reflets passent ainsi d'une facette et d'une pièce à l'autre sans cassure. Une coque ouverte que la remise à l'endroit automatique a tournée vers l'intérieur est retournée."""
    import atlas as AT, bmesh
    from mathutils.kdtree import KDTree
    o = objet(p, nom, angle=angle); bm = bmesh.new(); bm.from_mesh(o.data); seuls = [v for v in bm.verts if not v.link_faces]
    if seuls: bmesh.ops.delete(bm, geom=seuls, context="VERTS"); bm.to_mesh(o.data)
    bm.free()
    if not reg: AT.normales_ponderees(o); return o
    me = o.data; P, R = (np.concatenate([r[i] for r in reg]) for i in (0, 1)); t = KDTree(len(P)); nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons); X, vi, tot = np.empty(3 * nv), np.empty(nl, np.int32), np.empty(nf, np.int32); h = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
    for i, q in enumerate(P): t.insert(q, i)
    t.balance(); me.vertices.foreach_get("co", X); X = h(X.reshape(-1, 3)) / IN; pres = [[r[1] for r in t.find_range(q, tol)] for q in X]; m = math.cos(math.radians(ecart)); me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("loop_total", tot); f = np.repeat(np.arange(nf), tot)
    N = np.empty(3 * nf); me.polygons.foreach_get("normal", N); N = h(N.reshape(-1, 3)); w = np.zeros(nf)      # voix de chaque face : + si elle est tournée comme la surface
    for l in range(nl):
        k = pres[vi[l]]
        if k: d = R[k] @ N[f[l]]; w[f[l]] += d[int(np.argmax(np.abs(d)))]
    g = np.arange(nv)                                                              # îlots de faces cousues
    def tete(i):
        while g[i] != i: g[i] = g[g[i]]; i = g[i]
        return i
    s = np.r_[0, np.cumsum(tot)][:-1]
    for i, n in zip(s, tot):
        for k in vi[i + 1:i + n]: g[tete(k)] = tete(vi[i])
    c = np.array([tete(vi[i]) for i in s]); tort = [i for i in range(nf) if w[c == c[i]].sum() < -1e-6] if np.any(np.bincount(c, w, nv) < -1e-6) else []
    if tort: bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in tort]); bm.to_mesh(me); bm.free(); print("retourne", nom, len(tort))
    AT.normales_ponderees(o); me = o.data; C, N = np.empty(3 * nl), np.empty(3 * nf); me.corner_normals.foreach_get("vector", C); me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("normal", N); C, N, n = h(C.reshape(-1, 3)), h(N.reshape(-1, 3)), 0
    for l in range(nl):
        k = pres[vi[l]]
        if k: d = R[k] @ N[f[l]]; j = int(np.argmax(d)); C[l], n = (R[k[j]], n + 1) if d[j] > m else (C[l], n)
    me.normals_split_custom_set(np.stack([C[:, 0], -C[:, 2], C[:, 1]], 1).tolist()); me.update(); o["normales"] = "champ"; o["coins_exacts"] = round(n / nl, 3); return o
# @apres champ
def droit(o, amin=2.0, gain=.97):
    """tourne chaque grand îlot de planche dans sa plus petite boîte : les tôles en flèche se rangent alors bord à bord au lieu de laisser des coins vides. Même calcul des deux côtés de l'avion : les pièces partagées restent superposées."""
    import atlas as AT
    me = o.data; C = AT.coins(me); uv = C["uv"].copy(); g = AT.ilots(C); lc = g[C["fl"]]; A = np.bincount(g, C["au"]); od = np.argsort(lc, kind="stable"); bo = np.searchsorted(lc[od], np.arange(g.max() + 2)); boite = lambda q, t: np.prod(np.ptp(q @ np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]), axis=0))
    for i in np.nonzero(A > amin)[0]:
        l = od[bo[i]:bo[i + 1]]; q = uv[l]; m = np.floor(q.min(0)); q = q - q.mean(0); q0 = np.unique(np.round(q, 4), axis=0); T_ = np.radians(np.arange(0, 90, .5)); s = [boite(q0, t) for t in T_]; t = T_[int(np.argmin(s))]
        for h in (.1, .02): u = t + np.radians(h * np.arange(-5, 6)); t = float(u[int(np.argmin([boite(q0, x) for x in u]))])
        if boite(q0, t) > gain * boite(q0, 0): continue
        q = q @ np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); uv[l] = q - q.min(0) + m + .25
    AT.ecrit_uv(me, uv); return o
def toles(peau):
    """rend {(os, planche): bande} : joints et rangs de rivets de l'empennage, dans l'os de la pièce qui les porte et collés sur les faces de peau[os]. Les traits peints de la 0.7.0 (LIGNES) sont devenus ces bandes, au même endroit."""
    H, N = "joint_tole", "joint_noir"; R = {}; met = lambda os_, l, *p: R.setdefault((os_, l), []).extend(colle(k, peau[os_]) if os_ in peau else k for k in p)
    # direction : joint oblique du haut, plaque de charnière ; à droite, trappe ronde et rivets de la charnière du tab [M N14NX, N961PG]
    for c in (1, -1): met("QUEUE_DIRECTION", "H", filet(flanc_d(*fil([(92.85, -385.4), (87.42, -392.78)], 1.1), c)), filet(flanc_d(*fil([(51.75, -358.33), (46.25, -354.67), (47.05, -353.42)], 1.1), c)))
    y0, a0, r0, _ = TRAPPE_DIR; y = np.linspace(54.6, 29.4, 13); met("QUEUE_DIRECTION", "H", filet(flanc_d(*(q[:-1] for q in cercle(y0, a0, r0, 36)), -1), ferme=True), filet(flanc_d(y, ligne_tab_dir(y) + .30, -1), "rivets_peau_28")); met("QUEUE_TAB_DIR", "H", filet(flanc_d(y, ligne_tab_dir(y) - .42, -1), "rivets_peau_28"), filet(flanc_d(np.full(4, 55.25), np.linspace(-374.6, -379.2, 4)), "rivets_peau_28"))
    # dérive : joint et pied de l'arête dorsale, bord du détecteur de givre
    y = np.linspace(43.2, 30.7, 11); a = np.linspace(-301.6, -243.9, 40); P, n = sur_toit(_PIED_DOR(a) + .13, a)
    for c in (1, -1): met("FUSELAGE", "H", filet(flanc_d(y, A_JD(y), c)), filet((P * [c, 1, 1], n * [c, 1, 1]), "mastic_peint"))
    met("FUSELAGE", "H", filet(flanc_d(*(q[:-1] for q in cercle(*GIVRE, 3.48, 40)), -1), ferme=True))
    # couture des chambres du boudin de dérive : parallèle au bout bas, droite le long du bord arrière, parallèle au bout haut [M N14NX]
    g = lambda y: ba_derive(y) - 4.6 + .0345 * (y - 47); b, h = np.array([48.0, float(ba_derive(48.0))]), np.array([95.75, float(ba_derive(95.75))]); kb, kh = np.array([45.95, float(g(45.95))]), np.array([93.9, float(g(93.9))]); k = np.array([0, .012, .05, .12, .24, .42, .65, .88, 1.0])[:, None]; s = np.vstack([b + k * (kb - b), kb + np.linspace(0, 1, 27)[1:-1, None] * (kh - kb), (h + k * (kh - h))[::-1]]); P, n = flanc_d(s[:, 0], s[:, 1], 1, .06); P[[0, -1], 0] = 0; n[[0, -1]] = np.array([0, 1.0, 1.0626]) / math.hypot(1, 1.0626); met("FUSELAGE", "H", filet((np.vstack([P, (P * MIR)[1:-1][::-1]]), np.vstack([n, (n * MIR)[1:-1][::-1]])), ferme=True))
    # profondeurs : joint de la corne, trappes rondes du dessous, rivets de la nervure d'emplanture [M N2PD]
    x, a = fil([(89.78, -380.2), (89.97, -389.55)], 1.3); q = [filet(face_p(x, a, s)) for s in (1, -1)] + [filet(face_p(*(q[:-1] for q in cercle(x0, a0, r0, 36)), -1), ferme=True) for x0, a0, r0, *_ in TRAPPES_PROF] + [filet(face_p(np.full(6, x0), np.linspace(-385.6, -392.6, 6), s), "rivets_peau_19") for x0 in (3.95, 4.60) for s in (1, -1)]
    q = [colle(k, peau["QUEUE_PROFONDEUR_G"]) for k in q]; met("QUEUE_PROFONDEUR_G", "H", *q); met("QUEUE_PROFONDEUR_D", "H", *[miroir(k) for k in q])
    # cône : joint avant, noir ; joint du bout, par-dessous d'une emplanture à l'autre ; trappe rectangulaire d'emplanture, à droite [M N14NX, N2PD] [R plan du guide 900]
    f = coin(np.array([-12.6, -12.5, -12.4]), 0, 0, 0, 0, 0)[0]; t0 = float(th_y(17.5, A_JOINT)); t = np.linspace(t0, 2 * np.pi - t0, 40); t = np.where(t > np.pi, t - 2 * np.pi, t); met("FUSELAGE", "N", filet(sur_coque(t, np.full(40, A_JOINT)), N, .55)); t = np.linspace(float(th_x(1.24, A_JOINT)), float(th_y(f(.12, 0)[1, 1], A_JOINT)), 11)
    for c in (1, -1): met("FUSELAGE", "N", filet(sur_coque(c * t, np.full(11, A_JOINT)), N, .55))
    t0 = float(th_y(17.9, A_FIN + .1)); t = np.linspace(t0, 2 * np.pi - t0, 36); t = np.where(t > np.pi, t - 2 * np.pi, t); met("FUSELAGE", "H", filet(sur_coque(t, np.full(36, A_FIN + .1))))
    tb = Sur(tablier()); y = np.linspace(26.45, 26.92, 3); x = np.linspace(.86, -.86, 3); a = np.full(3, A_JOINT); met("FUSELAGE", "N", *[filet(q, N, .55) for q in (tb.flanc(y, a, 1), tb.haut(x, a), tb.flanc(y[::-1], a, -1))])      # il traverse le tablier [M N14NX]
    a = np.linspace(A_JOINT - .12, -375.4, 9); u, v = th_x(np.full(9, 2.45), a), th_y(np.interp(-a, [365, 376], [24.35, 23.3]), a); m = np.linspace(u[-1], v[-1], 5)[1:-1]; met("FUSELAGE", "H", filet(sur_coque(-np.r_[u, m, v[::-1]], np.r_[a, np.full(3, a[-1]), a[::-1]])))
    # emplanture : mastic au bord de la bride, sur le fuselage ; joint noir au bord de la lèvre, sur le plan (devant, dessous, le boudin touche la lèvre) [M N14NX, F-HAHF]
    f, p, *_ = coin(_UC, 0, 0, 0, 0, 0); q = [filet((f(W_BRIDE(_UC) + .05, 0), unit(f(W_BRIDE(_UC) + .05, 1.0) - f(W_BRIDE(_UC) + .05, 0))), "mastic_peint")]; w = []
    for k in (_UC < -.0001, _UC > 3.9): u = _UC[k]; f, p, *_ = coin(u, 0, 0, 0, 0, 0); g = W_LEVRE(u) + .035; w.append(filet((p(g, 0), unit(p(g, 1.0) - p(g, 0))), N, .5))
    q, w = ([colle(k, peau["FUSELAGE"]) for k in z] for z in (q, w)); met("FUSELAGE", "H", *q, *[miroir(k) for k in q]); met("FUSELAGE", "N", *w, *[miroir(k) for k in w])
    # porte de visite arrière, entre et autour des quilles [M N2PD]
    a = np.linspace(-315.2, -333.1, 12); P = au_dela(a, .92); x = float(P[0, 0]), float(P[-1, 0]); a = np.r_[-315.2, -314.75, -314.42, -314.3]; C = np.stack([x[0] - .9 * (1 - np.sqrt(1 - ((a + 315.2) / .9) ** 2)), a]); D = np.stack([x[1] - .9 * (1 - np.sqrt(1 - np.clip((a + 315.2) / .9, 0, 1) ** 2)), -333.1 - (a + 315.2)])
    m = np.linspace(1, -1, 9)[1:-1]; X = np.r_[C[0, ::-1][:-1], P[:, 0], D[0, 1:]]; Aa = np.r_[C[1, ::-1][:-1], P[:, 2], D[1, 1:]]; X, Aa = np.r_[X, D[0, -1] * m, -X[::-1], -C[0, -1] * m], np.r_[Aa, np.full(7, D[1, -1]), Aa[::-1], np.full(7, C[1, -1])]; met("FUSELAGE", "H", filet(sur_ventre(X, Aa), ferme=True))
    return {k: decal(*v) for k, v in R.items()}
def pieces():
    _DEC[0] = 0; L = []; M = np.diag([-1.0, 1, 1, 1]); reg = {}

    def d(p, nom, os_, lib, ref, ecl, **k):
        r = reg.get(id(p)); mi = k.pop("miroir", None); L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ecl, atlas=k.pop("atlas", "Q"), **k))
        if L[-1]["atlas"] == "Q": L[-1]["p"] = droit(champ(p, nom, r))
        if mi: L[-1]["p"]["miroir"] = mi                                             # gauche et droite d'une pièce symétrique : mêmes places sur la planche (atlas.py)

    def f(g, *a):
        """construit une pièce et retient les normales exactes que sa fonction a notées."""
        _NOR.clear(); q = g(*a); reg[id(q[0] if isinstance(q, tuple) else q)] = list(_NOR); garde.append(q); return q

    def deux(g, nom, os_, lib, ref, ecl, paire=True, **k):
        """pièce gauche, puis son miroir : dans nom, os_ et lib, {} devient G ou D, ou gauche ou droit ou droite. paire : les deux partagent leur place sur la planche."""
        if paire and k.get("atlas", "Q") == "Q": k["miroir"] = nom.format("")
        for c, s in (("G", 1), ("D", -1)):
            q = g
            if s < 0: q = miroir(g) if getattr(g, "sens", False) else g.T(M); garde.append(q); reg[id(q)] = [(P * MIR, N * MIR) for P, N in reg.get(id(g), [])]
            d(q, nom.format(c), os_.format(c), lib.format(*(("gauche", "gauche") if s > 0 else ("droit", "droite"))), ref, (ecl[0] * s, ecl[1], ecl[2]), **k)
    garde = []; _PEAU[0] = None
    # dérive et direction
    dv, ad = f(derive), f(arete_dorsale); d(dv, "QUEUE_DERIVE", "FUSELAGE", "Dérive : partie fixe, avec le creux où tourne le nez de la gouverne de direction", "[M] [R]", (0, 12, 0), niv=5)
    bd = f(boudin_derive); d(bd, "QUEUE_BOUDIN_DERIVE", "FUSELAGE", "Boudin de dégivrage de la dérive : il gonfle pour casser la glace", "[M] relief .06 [R] ; ouvert : base du bossage noyée dans le boudin", (0, 14, 10), niv=5, densite=.5, ouvert=1)
    sm = f(saumon); d(sm, "QUEUE_SAUMON", "FUSELAGE", "Saumon de dérive, devant la corne de la direction", "[M] [P]", (0, 20, 4), niv=5)
    d(ad, "QUEUE_ARETE_DORSALE", "FUSELAGE", "Arête dorsale : raccorde le toit au bord d'attaque de la dérive", "[M] [P]", (0, 10, 12), niv=5)
    dr = f(direction); d(dr, "QUEUE_DIRECTION_GOUVERNE", "QUEUE_DIRECTION", "Gouverne de direction, avec sa corne d'équilibrage en haut", "[M] [R]", (0, 12, -20), niv=5)
    td = f(tab_direction); d(td, "QUEUE_TAB_DIRECTION", "QUEUE_TAB_DIR", "Tab de direction : compense l'effort au palonnier", "[M] [P]", (0, 12, -28), niv=5)
    d(perditance(sur_derive(102.8, -396.4, 0, -1), nor_derive(102.8, -396.4, -1), (0, -.087, -1)), "QUEUE_PERDITANCE_DIRECTION", "QUEUE_DIRECTION", "Déperditeur statique de la direction, à droite du sommet : il évacue l'électricité de l'air", "[M] place, longueur [E] embase", (-6, 14, -26), niv=5, ouvert=1)
    # plan horizontal, profondeurs, tabs
    pl = f(plan_fixe); deux(pl, "QUEUE_PLAN_{}", "FUSELAGE", "Plan horizontal {0}, partie fixe", "[M] [R]", (24, 2, 0), niv=5)
    bp = f(boudin_plan); deux(bp, "QUEUE_BOUDIN_PLAN_{}", "FUSELAGE", "Boudin de dégivrage du plan horizontal {0}", "[M] [R]", (24, 2, 10), niv=5, densite=.5)
    pr = f(profondeur); nd = [(P * MIR, N * MIR) for P, N in reg[id(pr)]]; d(pr, "QUEUE_PROFONDEUR_GAUCHE", "QUEUE_PROFONDEUR_G", "Gouverne de profondeur gauche, avec sa corne d'équilibrage", "[M] [R]", (24, 2, -16), miroir="QUEUE_PROFONDEUR", niv=5); q = pr.T(M); garde.append(q); reg[id(q)] = nd; d(q, "QUEUE_PROFONDEUR_DROITE", "QUEUE_PROFONDEUR_D", "Gouverne de profondeur droite, avec sa corne d'équilibrage", "[M] [R]", (-24, 2, -16), miroir="QUEUE_PROFONDEUR", niv=5)
    bc = f(boudin_corne); deux(bc, "QUEUE_BOUDIN_CORNE_{}", "QUEUE_PROFONDEUR_{}", "Petit boudin de dégivrage de la corne de profondeur {1}", "[M]", (28, 2, -10), niv=5, densite=.6)
    g = f(lambda: tab_profondeur() + guignols_tab()); nd = [(P * MIR, N * MIR) for P, N in reg[id(g)]]; d(g, "QUEUE_TAB_GAUCHE", "QUEUE_TAB_PROF_G", "Tab de profondeur gauche, avec ses deux guignols triangulaires", "[M] [E] charnière", (24, 2, -24), miroir="QUEUE_TAB", niv=5, ouvert=1); q = g.T(M); garde.append(q); reg[id(q)] = nd; d(q, "QUEUE_TAB_DROITE", "QUEUE_TAB_PROF_D", "Tab de profondeur droit, avec ses deux guignols triangulaires", "[M] [E] charnière", (-24, 2, -24), miroir="QUEUE_TAB", niv=5, ouvert=1)
    deux(guignol(), "QUEUE_GUIGNOL_{}", "QUEUE_PROFONDEUR_{}", "Carénage des biellettes du tab, sous la profondeur {1}, avec le vérin du tab", "[M] six photos [E] vérin", (24, -6, -16), niv=5, ouvert=1)
    deux(biellettes_prof(), "QUEUE_BIELLETTES_{}", "QUEUE_BIELLES_PROF_{}", "Biellettes et traverse du tab de profondeur {0}, dans le carénage", "[E] : seuls les œils se voient au fond de la bouche", (24, -8, -20), niv=1, ouvert=1)
    deux(perditance(sur_plan(95.1, -386.5, 1), nor_plan(95.1, -386.5, 1), (.054, 0, -1)), "QUEUE_PERDITANCE_{}", "QUEUE_PROFONDEUR_{}", "Déperditeur statique de la corne de profondeur {1}", "[M] place, longueur [E] embase", (28, 8, -20), niv=5, ouvert=1)
    # cône, emplantures, feu
    cn = f(cone); d(cn, "QUEUE_CONE", "FUSELAGE", "Cône de queue en composite, derrière le dernier cadre du fuselage", "[M]", (0, 0, -26), niv=5, ouvert=1)
    cl = f(collet); deux(cl, "QUEUE_CONGE_{}", "FUSELAGE", "Congé d'emplanture {0} : carénage vissé entre le fuselage et le plan horizontal", "[M] [P]", (14, 0, 6), False, niv=5, ouvert=1)
    q = joint_cone(1) + joint_cone(-1) + joint_pied() + bouchons_pied(); d(q + q.T(M), "QUEUE_JOINTS", "FUSELAGE", "Joints en caoutchouc noir : pied de dérive, cône contre le plan, obturateurs ronds", "[M] [P]", (0, 4, -6), niv=5, ouvert=1)
    tb = tablier(); d(tb, "QUEUE_TABLIER", "FUSELAGE", "Tablier sous la gouverne de direction", "[M] longueur, hauteurs, largeur arrière [E] largeur avant", (0, 8, -8), niv=5)
    q, g, e = feu(); d(q, "QUEUE_FEU", "FUSELAGE", "Feu arrière blanc : grosse bague de métal, deux rangées de diodes et leur réflecteur", "[M] 960 vu de derrière [R] Ø 50 mm [E] profondeurs", (0, 0, -29), niv=5, ouvert=1); d(e, "QUEUE_FEU_DIODES", "FUSELAGE", "Diodes du feu arrière : feu de position et éclats blancs", "[M] 960 vu de derrière", (0, 0, -29.5), niv=5, atlas="L", ouvert=1); d(g, "QUEUE_FEU_VERRE", "FUSELAGE", "Glace du feu arrière", "[P] [R] Ø 40 mm", (0, 0, -30), niv=5, atlas="V", ouvert=1)
    # dessous, antennes, ferrures
    ql = f(quille); fixe_ = somme([dv, ad, bd, sm, pl, bp, cn, cl, tb, ql]); peau = {"FUSELAGE": Sur(fixe_), "QUEUE_DIRECTION": Sur(dr), "QUEUE_TAB_DIR": Sur(td), "QUEUE_PROFONDEUR_G": Sur(pr, bc)}; _PEAU[0] = peau["FUSELAGE"]; deux(ql, "QUEUE_QUILLE_{}", "FUSELAGE", "Quille ventrale {1}, en deux parties : l'arrière se démonte avec la porte de visite", "[M] [R]", (8, -14, 0), False, niv=5, ouvert=1)
    hv, vc, pu = vis_ventre(ql); q = f(ouies); r = reg[id(q)]; q = q + pu; garde.append(q); reg[id(q)] = r; d(q, "QUEUE_OUIES", "FUSELAGE", "Ouïes d'aération de la porte de visite arrière, entre les quilles, et trous de purge", "[M] vue arrière N2PD, redressée [E] 960", (0, -16, 0), niv=5, ouvert=1)
    q = f(antenne_nav)[0]; r = reg[id(q)]; _PEAU[0] = Sur(q); vn = antenne_nav()[1]; _PEAU[0] = peau["FUSELAGE"]; q = q + q.T(M); garde.append(q); reg[id(q)] = r + [(P * MIR, N * MIR) for P, N in r]; d(q, "QUEUE_ANTENNES_NAV", "FUSELAGE", "Antennes NAV : deux lames de part et d'autre de la dérive", "[M] [P] N2PD, N980D", (0, 16, 8), niv=5, ouvert=1)
    r = f(detecteur_givre)[0]; _PEAU[0] = Sur(fixe_, r); vg = detecteur_givre()[1]; _PEAU[0] = peau["FUSELAGE"]; d(r, "QUEUE_DETECTEUR_GIVRE", "FUSELAGE", "Détecteur de givre, à droite de la dérive : sa sonde vibre et sent la glace", "[M] [P] [E] profil du mât", (-14, 12, 0), niv=5, ouvert=1)
    hl, vl, gl = vis_longeron(); q, g = ferrures(); g = g + gl; d(q + g + g.T(M), "QUEUE_CHARNIERES", "FUSELAGE", "Charnières des gouvernes, trous du longeron du plan", "[E] formes, [M] places", (0, 5, -12), niv=5, ouvert=1)
    # vis et rivets à fleur : décalcomanies ; rivets à tête ronde : en relief
    vd, vp = vis_boudins(); va, rv = vis_arete(ad, dv); vr, ht = vis_racine(tb, cl, cn); _PEAU[0] = peau["QUEUE_DIRECTION"]; vq, hq = vis_direction(); _PEAU[0] = peau["QUEUE_PROFONDEUR_G"]; hp = vis_profondeur(); _PEAU[0] = None
    d(rv, "QUEUE_RIVETS_DERIVE", "FUSELAGE", "Rivets à tête ronde du pied de dérive", "[M] N14NX ; ouvert : base noyée dans la tôle", (0, 15, 9), niv=1, ouvert=1)
    d(decal(vd, va, vn, miroir(vn), vg, vc), "QUEUE_VIS_DERIVE", "FUSELAGE", "Vis de la dérive : boudin, arête dorsale, antennes NAV, détecteur de givre ; vis du dessous du cône", "[M] [P] N14NX", (0, 15, 9), niv=2, ouvert=1, atlas="U")
    deux(decal(vp, vl, vr), "QUEUE_VIS_PLAN_{}", "FUSELAGE", "Vis du plan horizontal {0} : boudin, longeron, congé d'emplanture, cône", "[M] [P] N14NX, N2PD", (20, 2, 8), niv=2, ouvert=1, atlas="U")
    d(vq, "QUEUE_VIS_DIRECTION", "QUEUE_DIRECTION", "Vis de la gouverne de direction : joint du haut, plaque de charnière, avant du tab", "[M] [P] N14NX, N961PG", (0, 12, -21), niv=2, ouvert=1, atlas="U")
    deux(hp, "QUEUE_VIS_PROFONDEUR_{}", "QUEUE_PROFONDEUR_{}", "Vis noyées dans la peinture de la profondeur {1} : fente du tab, corne, trappes rondes du dessous", "[M] [P] N2PD", (24, 2, -17), niv=2, ouvert=1, atlas="H")
    d(decal(hv, ht, miroir(ht), hl, miroir(hl)), "QUEUE_VIS_VENTRE", "FUSELAGE", "Vis noyées dans la peinture : porte de visite arrière, tablier, rivets du longeron du plan", "[M] [P]", (0, -17, 0), niv=2, ouvert=1, atlas="H")
    # joints de tôle, mastic, rangs de rivets affleurants
    t = toles(peau); t[("QUEUE_DIRECTION", "H")] = decal(t[("QUEUE_DIRECTION", "H")], hq); de = {"FUSELAGE": "de la partie fixe de l'empennage et de la porte de visite arrière", "QUEUE_DIRECTION": "de la gouverne de direction", "QUEUE_TAB_DIR": "du tab de direction", "QUEUE_PROFONDEUR_G": "de la profondeur gauche", "QUEUE_PROFONDEUR_D": "de la profondeur droite"}
    for (os_, l), q in t.items(): d(q, "QUEUE_TOLE" + ("_NOIRE" if l == "N" else "") + ("" if os_ == "FUSELAGE" else os_[5:]), os_, ("Joints noirs " if l == "N" else "Joints de tôle, mastic et rivets affleurants ") + de[os_], "[M] N14NX, N961PG, N2PD", (0, 0, 0), niv=2, ouvert=1, atlas=l)
    return L
