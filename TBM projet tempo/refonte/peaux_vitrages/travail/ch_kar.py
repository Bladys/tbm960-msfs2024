# -*- coding: utf-8 -*-
# pieces_fus_karman : ma partie ; coin_interieur, vis_coin, cloison_g, vis_joint_mur, rivets_coin intacts
L = [
('''import cotes_fuselage as F, surface_fuselage as S, tolerie as T''', '''import cotes_fuselage as F, surface_lisse, tolerie as T
S = surface_lisse.Peau()                          # la peau maillee : sans la marche de 2 a 3 mm a 125 degres, qui pliait le nez du carenage'''),
('''    q = po[:, 0] > 0; VV[1][q, :3] = _peau(VV[1][q, :3].reshape(-1, 3)).reshape(-1, 3, 3)
''', '''    pj = np.clip(np.minimum(g_ + 168, T_BAS + 168 - g_) / 16, 0, 1); pj = (pj * pj * (3 - 2 * pj))[:, None, None]; VV[1][:, :3] += pj * (_peau(VV[1][:, :3].reshape(-1, 3)).reshape(-1, 3, 3) - VV[1][:, :3])      # bride posee sur la peau ; le poids croit doucement a partir de a -168, ou elle cesse de s'en ecarter
'''),
('''    w = np.minimum(np.maximum(w, 1e-4), np.maximum(2 * x, 1e-4))
''', '''    w = np.maximum(w, 1e-4); x2 = np.maximum(2 * x, 1e-4); K = _table(); nz = np.clip(np.minimum(t + 152, K["T_BAS"] + 152 - t) / 12, 0, 1); nz = nz * nz * (3 - 2 * nz); w = np.minimum(w, x2) * (1 - nz) + nz * np.minimum((w ** -4.0 + x2 ** -4.0) ** -.25, np.minimum(w, x2))      # la fenetre ne deborde pas du bord ; au nez elle y tend sans cassure de courbure
'''),
]
def r(a, b): L.append((a, b))

# ---- coque : mode rangs
r('''vif=False, vue=.02, nor=NOR, enf=.03, tolb=.010):
    """panneau mince ferme :''', '''vif=False, vue=.02, nor=NOR, enf=.03, tolb=.010, rangs=False):
    """rangs : la face vue garde ses quadrangles en rangs reguliers et ses normales exactes, sans allegement au hasard.
    panneau mince ferme :''')
r('''P, N, UV, G, C, M = _soude(L) if vif else _affine(L, _soude(L)); us =''', '''P, N, UV, G, C, M = _soude(L) if vif or rangs else _affine(L, _soude(L)); us =''')
r('''    if not vif:                                   # bord, puis face vue : normales exactes gardees, moins de points la ou la nappe est presque plate
''', '''    if rangs: G1 = G
    elif not vif:                                 # bord, puis face vue : normales exactes gardees, moins de points la ou la nappe est presque plate
''')

# ---- grilles regulieres
r('''def _haut(A_, n, **k):
    A_ = np.asarray(A_, float); return np.repeat(A_[:, None], n + 1, 1), noeuds(A_, n, **k)


def _colle(H, b):
    """raccorde une grille (t, s) au bord donne (t, s) : la derniere rangee devient b, fondu sur les rangees donnees en poids."""
    return H
''', '''def stations(t0, t1, n, angle=4.0, m=161):
    """n + 1 stations de t0 a t1, serrees la ou la nappe tourne d'une section a l'autre : pas egaux en (longueur + angle x radians), mesures sur les trois quarts exterieurs de la section."""
    t = np.linspace(t0, t1, m); s_ = np.linspace(.3, 5, 40); A_, B_ = np.meshgrid(t, s_, indexing="ij"); P, N = nappe(A_, B_), normale(A_, B_); d = np.linalg.norm(np.diff(P, axis=0), axis=2) + angle * np.arccos(np.clip((N[1:] * N[:-1]).sum(2), -1, 1)); d = np.percentile(d, 85, axis=1)
    for _ in range(6): d = np.r_[d[0], (d[:-2] + 2 * d[1:-1] + d[2:]) / 4, d[-1]]
    X = np.r_[0, np.cumsum(d)]; return np.interp(np.linspace(0, X[-1], n + 1), X, t)
''')
r('''    n = 14; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128, T1 + 134.5, 66)
    th = np.r_[np.array([A_JOINT1 + CREUX, -173.5, -171, -168, -165, -162, -159, -156, -153, -150, -147, -144.5, -142, -139.5, -137.5, -135.7, -134.0]), np.linspace(-134, T1 + 128, 30)[1:]]; sh = noeuds(th, n, angle=2.2)
''', '''    n = 20; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128, T1 + 134.5, 66); th = stations(A_JOINT1 + CREUX, T1 + 128, 54); sh = noeuds(th, n, angle=5.0)
''')
r('''    return coque("KARMAN_CARENAGE_AV_" + "GD"[sg < 0], [pan(tn, sh)], sg, tolb=.006)''', '''    return coque("KARMAN_CARENAGE_AV_" + "GD"[sg < 0], [pan(tn, sh)], sg, rangs=True)''')

r('''def zigzag(e):
''', '''G_DES = (0, .035, .055, .075, .095, .12, .15, .19, .27, .35, .425, .5, .5375, .575, .6125, .65, .69, .73, .765, .8, .85, .9, .96, 1.0)      # colonnes du panneau du dessous : serrees dans l'arrondi interieur et du cote de l'aile


def zigzag(e, G0=G_ZIG):
''')
r('''X = [x[0] - 1]; G = np.array(G_ZIG)
''', '''X = [x[0] - 1]; G = np.array(G0)
''')
r('''    n = len(G_ZIG) - 1; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128, T1 + 134.5, 45); g = np.array(G_ZIG); L =''', '''    n = len(G_DES) - 1; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128, T1 + 134.5, 45); g = np.array(G_DES); L =''')
r('''gz, z = zigzag(-CREUX)
    A_ = [-134.0, -136, -138, -140, -142.2, -145, -148.5, -152, -156, -160, -164, -168.5]; R = np.array([0, .02, .04, .07, .1, .15, .2, .28, .38, .5, .65, .82]); A2 =''', '''gz, z = zigzag(-CREUX, G_DES)
    A_ = [-134.0, -135, -136, -137, -138, -139, -140, -141.1, -142.2, -143.6, -145, -146.7, -148.5, -152, -156, -160, -164, -168.5]; R = np.interp(-np.array(A_), [134, 136, 138, 140, 142.2, 145, 148.5, 152, 156, 160, 164, 168.5], [0, .02, .04, .07, .1, .15, .2, .28, .38, .5, .65, .82]); A2 =''')
r('''    t, s_ = bas_de_g(A2, G2); return coque("KARMAN_CARENAGE_DESSOUS_" + "GD"[sg < 0], [pan(np.concatenate([t0[None], t]), np.concatenate([s0[None], s_]))], sg)''', '''    t, s_ = bas_de_g(A2, G2); return coque("KARMAN_CARENAGE_DESSOUS_" + "GD"[sg < 0], [pan(np.concatenate([t0[None], .5 * (t0 + t[0])[None], t]), np.concatenate([s0[None], .5 * (s0 + s_[0])[None], s_]))], sg, rangs=True)''')

# arrondi de l'arete : 4 colonnes en haut, 3 en bas
r('''f = np.array([.62, .3, 0])[k - t.shape[1]:]; r = _rogne(t) if haut else 0 * t; return _groupe(t, s_de_arc(t, np.concatenate([H * (L - e)[:, :k], (L - r)[:, k:] - f * (e - r)[:, k:] if haut else L[:, k:]], 1)))''', '''f = np.array([.72, .46, .22, 0] if haut else [.68, .34, 0])[k - t.shape[1]:]; r = _rogne(t) if haut else 0 * t; return _groupe(t, s_de_arc(t, np.concatenate([H * (L - e)[:, :k], (L - r)[:, k:] - f * (e - r)[:, k:]], 1)))''')
r('''gz, z = zigzag(CREUX); z = np.r_[z, z[-1]]; R =''', '''gz, z = zigzag(CREUX); z = np.r_[z, [z[-1]] * 3]; R =''')
r('''a1 = np.r_[float(c(y0)), c(y), np.full(4, A_COUPE - e)]; s1 = s_de_y(a1[1:-4], y); l = arcs(a1[1:-4], s1)[0]; L = (longueurs(a1)[:, 5] - _ext(a1)); return a1, np.r_[0, l / L[1:-4], 1.0]''', '''a1 = np.r_[float(c(y0)), c(y), np.full(5, A_COUPE - e)]; s1 = s_de_y(a1[1:-5], y); l = arcs(a1[1:-5], s1)[0]; L = (longueurs(a1)[:, 5] - _ext(a1)); return a1, np.r_[0, l / L[1:-5], 1.0]''')
r('''t = np.concatenate([np.repeat(A0[:, None], n + 3, 1), -190 + r * (a1 + 190)[None]])''', '''t = np.concatenate([np.repeat(A0[:, None], n + 4, 1), -190 + r * (a1 + 190)[None]])''')
r('''    return coque("KARMAN_CARENAGE_AR_G", [U, L1, _couture(L1, L2), L3], 1)''', '''    return coque("KARMAN_CARENAGE_AR_G", [U, L1, _couture(L1, L2), L3], 1, rangs=True)''')
r('''np.repeat(A3[:, None], n + 3, 1)]); H = np.concatenate([H1''', '''np.repeat(A3[:, None], n + 4, 1)]); H = np.concatenate([H1''')
r('''_groupe(tb, s_de_arc(tb, l))))], 1, fin_dos="interieur_noir")''', '''_groupe(tb, s_de_arc(tb, l))))], 1, fin_dos="interieur_noir", rangs=True)''')
r('''H0[q] = H0[q] * (1 - w[q]) + w[q] * rang(A0[q]); t0 = np.repeat(A0[:, None], n + 3, 1)''', '''H0[q] = H0[q] * (1 - w[q]) + w[q] * rang(A0[q]); t0 = np.repeat(A0[:, None], n + 4, 1)''')
r('''H3[q] = H3[q] * (1 - w[q]) + w[q] * rang(A3[q]); t3 = np.repeat(A3[:, None], n + 3, 1)''', '''H3[q] = H3[q] * (1 - w[q]) + w[q] * rang(A3[q]); t3 = np.repeat(A3[:, None], n + 4, 1)''')
r('''ti = np.repeat(ai[:, None], n + 3, 1)''', '''ti = np.repeat(ai[:, None], n + 4, 1)''')
r('''    return coque("KARMAN_CARENAGE_AR_D", [U0, _couture(U0, U1), _couture(U0, U2), Q, _couture(U2, _couture(U1, U3)), B], -1)''', '''    return coque("KARMAN_CARENAGE_AR_D", [U0, _couture(U0, U1), _couture(U0, U2), Q, _couture(U2, _couture(U1, U3)), B], -1, rangs=True)''')

# ---- dos des carenages que rien ne montre
r('''nor=NOR, enf=.03, tolb=.010, rangs=False):
    """rangs : la face vue garde ses quadrangles en rangs reguliers et ses normales exactes, sans allegement au hasard.
''', '''nor=NOR, enf=.03, tolb=.010, rangs=False, sans_dos=False):
    """rangs : la face vue garde ses quadrangles en rangs reguliers et ses normales exactes, sans allegement au hasard. sans_dos : la face contre l'avion n'est pas modelisee, les chants restent.
''')
r('''G if vif else G1, tol, None if vif else .03, .06)[0]; ile = {}''', '''G if vif else G1, tol, None if vif else .03, .06)[0] if not sans_dos else []; ile = {}''')
r('''[pan(tn, sh)], sg, rangs=True)''', '''[pan(tn, sh)], sg, rangs=True, sans_dos=True)''')
r('''np.concatenate([s0[None], .5 * (s0 + s_[0])[None], s_]))], sg, rangs=True)''', '''np.concatenate([s0[None], .5 * (s0 + s_[0])[None], s_]))], sg, rangs=True, sans_dos=True)''')

# ---- vis : rondelle en un rang de faces, tete en pastille
r('''def vis_ras(r=.15, n=10, h=.012):
''', '''def rondelles(nom, Ms, r=.25, rt=.150, n=14):
    """rondelles cuvettes inox des vis apparentes : un seul rang de faces, le creux vient des normales (planche des bandes, metal brosse) ; la tete est une pastille posee dessus (tetes)."""
    import rubans as RB
    b = RB.B["metal_brosse"]; c = np.linspace(0, 2 * PI, n, endpoint=False); C = np.stack([np.cos(c), np.sin(c), 0 * c], 1); Z = np.array([0, 0, 1.0]); V, F_, N, UV = [], [], [], []
    for q, M in enumerate(Ms):
        M = np.asarray(M, float); R_, p = M[:3, :3], M[:3, 3]; o = len(V); X = np.r_[r * C - .012 * Z, rt * C + .016 * Z]; W = np.r_[.77 * C + .64 * Z, -.42 * C + .91 * Z] @ R_.T; V += list(X @ R_.T + p); uv = np.stack([(X[:, 0] * 25.4 + 17.0 * q) / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (.5 + X[:, 1] * 25.4 / b["haut_mm"])], 1)
        for i in range(n):
            j = (i + 1) % n; f = (i, j, n + j, n + i); f = f if np.linalg.det(R_) > 0 else f[::-1]; F_.append(tuple(o + k for k in f)); N += [W[k] for k in f]; UV += [uv[k] for k in f]
    return T._objet(nom, np.array(V), F_, np.array(N), np.array(UV), ["bande"] * len(F_))


def tetes(Ms, d=.30, z=.003):
    """tetes de vis inox en pastilles, de diametre d pouces (le motif de la planche fait 6,4 mm)."""
    import rubans as RB
    b = RB.B["vis_inox"]; c = b["haut_mm"] / 2; h = c * d / 6.4; du, vm, dv = c / b["tuile_mm"], (b["v0"] + b["v1"]) / 2, (b["v1"] - b["v0"]) / 2; V, F_, UV = [], [], []
    for i, M in enumerate(Ms):
        M = np.asarray(M, float); o = len(V); u = (i % b["motifs"] + .5) / b["motifs"]; V += [(M @ (x * h, y * h, z, 1))[:3] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f, w = (0, 1, 2, 3), [(u - du, vm - dv), (u + du, vm - dv), (u + du, vm + dv), (u - du, vm + dv)]
        if np.linalg.det(M[:3, :3]) < 0: f, w = f[::-1], w[::-1]
        F_.append(tuple(o + k for k in f)); UV.append(w)
    p = geo.Piece().ajoute(np.array(V), F_, UV, "couture"); p.sens = True; return p


def vis_ras(r=.15, n=10, h=.012):
''')
r('''def vis_bande(sg):
    """vis apparentes de la bande superieure, du nez et des joints."""
''', '''def places_bande(sg):
    """vis apparentes de la bande superieure, du nez et des joints : reperes poses sur le carenage fini."""
''')
r('''c = "GD"[sg < 0]; return T.seme(vis_cuvette(), assoit(reperes(np.r_[t, t2, t3], np.r_[s_, s2, s3], sg), ["KARMAN_CARENAGE_AV_" + c, "KARMAN_CARENAGE_AR_" + c], .2))''', '''c = "GD"[sg < 0]; return assoit(reperes(np.r_[t, t2, t3], np.r_[s_, s2, s3], sg), ["KARMAN_CARENAGE_AV_" + c, "KARMAN_CARENAGE_AR_" + c], .2)''')
r('''    return T.seme(vis_ras(), assoit(reperes(np.r_[t, t2, tj], np.r_[s_, s2, sj], sg), ["KARMAN_CARENAGE_%s_%s" % (x, "GD"[sg < 0]) for x in ("AV", "DESSOUS", "AR")]))''', '''    return tetes(assoit(reperes(np.r_[t, t2, tj], np.r_[s_, s2, sj], sg), ["KARMAN_CARENAGE_%s_%s" % (x, "GD"[sg < 0]) for x in ("AV", "DESSOUS", "AR")]))''')
r('''        met(lambda: vis_bande(sg), "KARMAN_VIS_" + c, "FUSELAGE", "Vis à rondelle cuvette qui tiennent le carénage %s" % cote, "[M] [R]", (18 * sg, 3, 4), densite=1.3, niv=1, ouvert=1)
        met(lambda: vis_dessous(sg), "KARMAN_VIS_DESSOUS_" + c, "FUSELAGE", "Vis affleurantes du dessous du carénage %s" % cote, "[R] [E]", (10 * sg, -18, 0), densite=1.0, niv=1, ouvert=1)
''', '''        met(lambda: rondelles("KARMAN_VIS_" + c, places_bande(sg)), "KARMAN_VIS_" + c, "FUSELAGE", "Rondelles cuvettes des vis qui tiennent le carénage %s" % cote, "[M] [R]", (18 * sg, 3, 4), atlas="R", niv=2, ouvert=1)
        met(lambda: tetes(places_bande(sg), z=.019), "KARMAN_VIS_TETES_" + c, "FUSELAGE", "Têtes inox des vis du carénage %s, au fond de leur rondelle" % cote, "[M] [R]", (18 * sg, 3, 4), atlas="U", niv=1, ouvert=1)
        met(lambda: vis_dessous(sg), "KARMAN_VIS_DESSOUS_" + c, "FUSELAGE", "Vis affleurantes du dessous du carénage %s" % cote, "[R] [E]", (10 * sg, -18, 0), atlas="U", niv=1, ouvert=1)
''')

# ---- niveaux des carenages, purges allegees
r('''choix = [x for x in os.environ.get("KARMAN_CHOIX", "").split(",") if x]''', '''NIV = dict(niv=5, part1=.6, part2=.3, part3=.15, garde=1); choix = [x for x in os.environ.get("KARMAN_CHOIX", "").split(",") if x]''')
r('''nez devant l'aile et bande supérieure" % cote, "[M] [R]", (14 * sg, 2, 6))''', '''nez devant l'aile et bande supérieure" % cote, "[M] [R]", (14 * sg, 2, 6), **NIV)''')
r('''panneau du dessous, bombé au droit de la roue" % cote, "[M] [R]", (8 * sg, -14, 0), densite=.8)''', '''panneau du dessous, bombé au droit de la roue" % cote, "[M] [R]", (8 * sg, -14, 0), densite=.8, **NIV)''')
r('''jusque sous le seuil de la porte de cabine", "[M] [P]", (14, -2, -4))''', '''jusque sous le seuil de la porte de cabine", "[M] [P]", (14, -2, -4), **NIV)''')
r('''porté par la porte de cabine", "[M] [P]", (16, 0, -6))''', '''porté par la porte de cabine", "[M] [P]", (16, 0, -6), **NIV)''')
r('''percée pour la porte à oxygène", "[M] [R]", (-14, -2, -6))''', '''percée pour la porte à oxygène", "[M] [R]", (-14, -2, -6), **NIV)''')
r('''[(-.06, 1.32), (.022, 1.30), (.022, 0)], 40, "rouge_peint"''', '''[(-.06, 1.32), (.022, 1.30), (.022, 0)], 28, "rouge_peint"''')
r('''(.058, .27), (.030, .24), (.030, 0)], 18, fins''', '''(.058, .27), (.030, .24), (.030, 0)], 14, fins''')
r('''(.03, .50), (.006, .48), (.006, 0)], 24, fins''', '''(.03, .50), (.006, .48), (.006, 0)], 16, fins''')
