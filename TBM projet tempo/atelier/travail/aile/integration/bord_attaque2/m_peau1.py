M = [
 # --- outil : tube a finitions par colonne (levre du spoiler : roule peint, retour gris)
 ('def boucle(P, fin):\n    """tube de section fermee (n sections, m points, 3) -> solide avec ses deux bouts, oriente vers l\'exterieur"""',
  'def boucle(P, fin, fins=None):\n    """tube de section fermee (n sections, m points, 3) -> solide avec ses deux bouts, oriente vers l\'exterieur ; fins : une finition par cote de la section"""'),
 ('p = ouverte(Piece().ajoute(V, F, UV, fin)); return p if vol > 0 else retourne(p)', 'p = ouverte(Piece().ajoute(V, F, UV, list(fins) * (n - 1) + [fin, fin] if fins else fin)); return p if vol > 0 else retourne(p)'),
 # --- defaut 20 : matiere des quatre pieces du logement du spoiler
 ('PEINT, BLANC, NID, JAUNE = "fuselage_ext", "aile_int_blanc", "nid_blanc", "primaire_jaune"', 'PEINT, BLANC, NID, JAUNE = "fuselage_ext", "aile_int_blanc", "nid_blanc", "primaire_jaune"; GRIS_SP, FOND_SP = "soute_gris", "anodise_gris"      # logement du spoiler : gris sombre, un peu plus au fond [P] N2PD spoiler leve, N101NX'),
 ('q.append(boucle(np.stack([PEAU.point(uv(X, A - e - .004, "h"), z - .003) for e, z in pr], 1), BLANC))', 'q.append(boucle(np.stack([PEAU.point(uv(X, A - e - .004, "h"), z - .003) for e, z in pr], 1), GRIS_SP, [PEINT] * 3 + [GRIS_SP] * 5))'),
 ('R.append(dict(p=nappe(q, BLANC, vers=(0, 1, 0)), nom="AILE_FOND_SPOILER"', 'R.append(dict(p=nappe(q, FOND_SP, vers=(0, 1, 0)), nom="AILE_FOND_SPOILER"'),
 ('np.stack([X, bas, a], 1)[::-1]])), d0=-.06, fin=BLANC, fin_dos=BLANC, biseau=.012), nom=nom, libelle=l, ref="[C] N101NX", eclate=(0, 5, 3)', 'np.stack([X, bas, a], 1)[::-1]])), d0=-.06, fin=GRIS_SP, fin_dos=GRIS_SP, biseau=.012), nom=nom, libelle=l, ref="[C] N101NX", eclate=(0, 5, 3)'),
 # --- defaut 18 : plaques de visite
 ('n = 36; t = lin(0, 2 * np.pi, n + 1)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); vis = tete_plate(.165, 9, .005, "vis_peinte", "gris_radiateur", .50, .13); an =',
  'n = 72; t = lin(0, 2 * np.pi, n + 1)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); vis = tete_plate(.185, 12, .005, "acier_nu", "fond_vis", .56, .14); an ='),
 ('libelle="Rainure des plaques de visite", ref="[M] N101NX"', 'libelle="Trait de mastic autour des plaques de visite", ref="[M] N101NX, N961PG"'),
 ('libelle="Vis des plaques de visite, tête fraisée cruciforme de 8 mm", ref="[M] N101NX : 20 ou 24 par plaque"', 'libelle="Vis des plaques de visite, tête fraisée cruciforme de métal nu, 9,4 mm", ref="[M] N101NX : 20 ou 24 par plaque, tête .059 du diamètre ; foncées aussi sur N850BN, RIAT 2019 et N4MD"'),
 ('"""disques, rainures et vis des plaques K"""', '"""disques, traits et vis des plaques K. Le trait noir est pose .003 in au-dessus de la peau et mord sur les deux bords : c\'est lui, et non le trou de la peau (36 cotes), qui donne le cercle que l\'on voit"""'),
 ('P = np.concatenate([o + c * (R + .06), o + c * (R - .05)]); l = 2 * np.pi * R / n; B.append(Piece().ajoute(PEAU.point(P, np.r_[np.full(n, -.03), np.full(n, -.012)]), an,',
  'P = np.concatenate([o + c * (R + .019), o + c * (R - .005)]); l = 2 * np.pi * R / n; B.append(Piece().ajoute(PEAU.point(P, .003), an,'),
 # --- defaut 18 : vis des boudins
 ('''    """vis cruciforme de 8 mm au creux de sa coupelle grise bombee de 15 mm ; base ouverte, posee sur la bandelette du boudin"""
    n = 12; t = lin(0, 2 * np.pi, n + 1)[:-1]; V = [(math.cos(q) * r, math.sin(q) * r, z) for r, z in ((.293, .0), (.19, .030), (.165, .026)) for q in t]; F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(1) for i in range(n)] + [tuple(range(n, 2 * n))]; M = ["alu_brosse"] * n + ["visserie"]; V = V[:2 * n]
    for k, (a, b) in enumerate(((.105, .026), (.026, .105))): o = len(V); z = .0312 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; F.append((o, o + 1, o + 2, o + 3)); M.append("fond_vis")
''',
  '''    """vis cruciforme de 8,7 mm, bronze pale, au creux d'une coupelle de 15 mm d'un gris mat, creusee vers la vis ; trait noir entre les deux ; base ouverte, posee sur la bandelette du boudin [M] F-HEGM (tete .53 a .62 de la coupelle, coupelle a .26 du blanc de la peau), N101NX (.63). 70 triangles"""
    n, m = 20, 12; V = [(r * math.cos(q), r * math.sin(q), z) for r, z, k in ((.293, .018, n), (.192, .003, m), (.166, .0, m), (.172, .008, m)) for q in lin(0, 2 * np.pi, k + 1)[:-1]]; F, M, i, j = [], [], 0, 0
    while i < n or j < m:      # couronne de 20 points dehors, 12 dedans
        if j == m or (i < n and (i + .5) / n <= (j + .5) / m): F.append((i, (i + 1) % n, n + j % m)); i += 1
        else: F.append((i % n, n + (j + 1) % m, n + j)); j += 1
    M = ["gris_radiateur"] * len(F); F += [(n + k, n + (k + 1) % m, n + m + (k + 1) % m, n + m + k) for k in range(m)] + [tuple(range(n + 2 * m, n + 3 * m))]; M += ["fond_vis"] * m + ["inox_bleui"]
    for k, (a, b) in enumerate(((.105, .026), (.026, .105))): o = len(V); z = .0092 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; F.append((o, o + 1, o + 2, o + 3)); M.append("fond_vis")
'''),
 # --- defaut 2 : marche taillee dans les faces de l'extrados
 ('''def marche():
    """quadrilatere a coins presque vifs, colle au bord du boudin (.15 in) et au karman [M] F-WWRR, DGA 1372, F-HAHF"""
''',
  '''def taillee(nom, o, C, d, fin, biseau=.012, pied=-.004):
    """piece mince taillee dans les faces MEMES de la tole o (dont l'UV est la carte de la peau, en pouces), levees de d suivant la normale : la peau ne peut passer devant nulle part. C : contour convexe (u, v) ; biseau et chant tout autour, pas de dos"""
    C = T.direct(np.asarray(C, float)); Ci = T.decale(C, -biseau); me = o.data; w = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", w); w = w.reshape(-1, 2).astype(float); lv = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); X = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); X = np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1) / .0254; lo, hi = Ci.min(0), Ci.max(0); P, F = np.zeros((0, 5)), []
    for f in me.polygons:
        i = np.arange(f.loop_start, f.loop_start + f.loop_total); q = np.concatenate([w[i], X[lv[i]]], 1)
        if (q[:, :2].max(0) < lo).any() or (q[:, :2].min(0) > hi).any(): continue
        for a, b in zip(Ci, np.roll(Ci, -1, 0)):      # decoupe par chaque cote du contour
            s = (b[0] - a[0]) * (q[:, 1] - a[1]) - (b[1] - a[1]) * (q[:, 0] - a[0]); r = []
            for k in range(len(q)):
                l = (k + 1) % len(q)
                if s[k] >= 0: r.append(q[k])
                if (s[k] >= 0) != (s[l] >= 0): r.append(q[k] + s[k] / (s[k] - s[l]) * (q[l] - q[k]))
            q = np.array(r).reshape(-1, 5)
            if len(q) < 3: break
        if len(q) < 3: continue
        c = []
        for p in q:      # soude les points communs a deux faces
            e = np.abs(P[:, :2] - p[:2]).max(1) if len(P) else np.ones(1); k = int(e.argmin())
            if e[k] > 2e-4: P = np.concatenate([P, p[None]]); k = len(P) - 1
            if not c or (c[-1] != k and c[0] != k): c.append(k)
        if len(c) > 2: F.append(tuple(c))
    D = {}; ar = {(f[k], f[(k + 1) % len(f)]) for f in F for k in range(len(f))}; D = {a: b for a, b in ar if (b, a) not in ar}; L = [min(D)]
    while D[L[-1]] != L[0]: L.append(D[L[-1]])
    if len(L) != len(D): raise ValueError("%s : bord en plusieurs morceaux" % nom)
    N = PEAU.normale(P[:, :2]); n, k = len(P), len(L); c = P[L, :2]; E = c + T._dehors(c) * biseau; B = P[L, 2:] + PEAU.point(E) - PEAU.point(c); NE = PEAU.normale(E); W = PEAU.point(E + T._dehors(c) * .02) - PEAU.point(E); W = unite(W - (W * NE).sum(1, keepdims=True) * NE); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(c, -1, 0) - c, axis=1))]
    NC = [N[i] for f in F for i in f]; UV = [P[i, :2] for f in F for i in f]; F = list(F)
    for A, B0, NA, NB, z0, z1 in ((np.array(L), np.arange(k) + n, N[L], W, 0, biseau), (np.arange(k) + n, np.arange(k) + n + k, W, W, biseau, d - pied)):
        for i in range(k): l = (i + 1) % k; F.append((A[i], B0[i], B0[l], A[l])); NC += [NA[i], NB[i], NB[l], NA[l]]; UV += [(6000 + s[i], -z0), (6000 + s[i], -z1), (6000 + s[i + 1], -z1), (6000 + s[i + 1], -z0)]
    o = T._objet(nom, np.concatenate([P[:, 2:] + d * N, B + (d - biseau) * NE, B + pied * NE]), F, np.array(NC), np.array(UV), [fin] * len(F)); o["ouvert"] = 1; return o


def marche():
    """quadrilatere a coins presque vifs, colle au bord du boudin (.15 in) et au karman [M] F-WWRR, DGA 1372, F-HAHF ; taille dans les faces de l'extrados, .030 in au-dessus d'elles"""
'''),
 ('return [dict(p=T.tole("AILE_MARCHE", PEAU, T.arrondi(p, r, .08), d0=-.004, d1=.028, biseau=.010, maille=(2.9, .62), bord=(2.9, .62), fin="antiderapant", dos=False), nom="AILE_MARCHE"',
  'return [dict(p=taillee("AILE_MARCHE", T.bpy.data.objects["AILE_EXTRADOS"], T.arrondi(p, r, .08), .030, "antiderapant"), nom="AILE_MARCHE"'),
 # --- defaut 19 : marche du panneau fixe
 ('''    """filet clair de l'extrados, dans le prolongement du bord avant du spoiler jusqu'au plan de bout du volet, puis le long de ce plan jusqu'au joint de l'aileron [M] DGA 1372"""
    x, a = G.ouverture_spoiler()[5]; a1 = float(a) + .33; xp = float(x_dans(FIXE_E, a1, "h")); a2 = plan_a(FIXE_E, G.AILERON_H, "h") + .06; return [dict(genre="joint", largeur=.02, P=_seg(y_haut, float(x) + .1, a1, xp, a1)), dict(genre="joint", largeur=.02, P=_seg(y_haut, xp, a1, float(x_dans(FIXE_E, a2, "h")), a2))]
''',
  '''    """trait fonce au pied du bord exterieur du panneau fixe (panneau_fixe), jusqu'au joint de l'aileron ; le bord avant, lui, est clair : c'est sa marche qui prend la lumiere [M] DGA 1372"""
    a1, a2 = A_PF, plan_a(FIXE_E, G.AILERON_H, "h") + .06; return [dict(genre="joint", largeur=.03, P=_seg(y_haut, float(x_dans(FIXE_E, a1, "h")) + .012, a1, float(x_dans(FIXE_E, a2, "h")) + .012, a2))]
'''),
 ('''def joints():
    """petit joint noir au ras''',
  '''A_PF = -163.45                                         # bord avant du panneau fixe, au coin exterieur ; il recule de .15 in par pouce vers l'interieur
def panneau_fixe():
    """marche de 1 mm au bord du panneau fixe qui prolonge le logement du spoiler vers l'aileron : il recouvre la peau devant lui et du cote de l'aileron [M] DGA 1372, coin avant exterieur (199,5 ; -163,45) et bord avant (196,4 ; -163,9) a .3 in pres. La surepaisseur meurt vers l'interieur en 1,3 in avec les normales de la peau : seule la marche se voit"""
    Q = []; w = 1.3; xe = lambda a: float(x_dans(FIXE_E, a, "h")); xb = xe(A_PF)      # (x, a de la crete, hauteur, pied : dx, da, retour vers l'interieur : dx, da)
    for x, h in ((196.56, .006), (197.25, .034), (197.95, .036)): Q.append((x, A_PF + .145 * (x - xb), h, 0, .07, 0, -w))
    Q.append((xb - .03, A_PF, .036, .03, .07, -w, -w))
    for a, h in ((-165.0, .036), (-166.0, .036), (plan_a(FIXE_E, G.AILERON_H, "h"), .036), (-167.7, .020), (-168.4, .004)): Q.append((xe(a) - .03, a, h, .028, 0, -w, 0))
    Q = np.array(Q); n = len(Q); c = np.stack([uv(Q[:, 0] + Q[:, 3], Q[:, 1] + Q[:, 4], "h"), uv(Q[:, 0], Q[:, 1], "h"), uv(Q[:, 0] + Q[:, 5], Q[:, 1] + Q[:, 6], "h")]); V = np.stack([PEAU.point(q, z) for q, z in zip(c, (np.full(n, -.004), Q[:, 2], np.full(n, .0015)))]); N = np.stack([PEAU.normale(q) for q in c]); F, NC, UV = [], [], []
    for r in range(2):
        for i in range(n - 1):
            f = [(r, i), (r + 1, i), (r + 1, i + 1), (r, i + 1)]; m = np.cross(V[f[1]] - V[f[0]], V[f[3]] - V[f[0]]); f, m = (f, m) if m @ N[r, i] > 0 else (f[::-1], -m); F.append(tuple(a * n + b for a, b in f)); NC += [N[q] if r else m for q in f]; UV += [c[q] if r else (6100 + i + .5 * (q[1] - i), .1 * q[0]) for q in f]
    o = T._objet("AILE_PANNEAU_FIXE", V.reshape(-1, 3), F, np.array(NC), np.array(UV, float), [PEINT] * len(F)); o["ouvert"] = 1; return [dict(p=o, nom="AILE_PANNEAU_FIXE", libelle="Bord du panneau fixe entre le spoiler et l'aileron, qui recouvre la peau", ref="[M] DGA 1372 ; [E] hauteur de la marche", eclate=(0, 13, 0), atlas="W", ouvert=1, niv=2)]


def joints():
    """petit joint noir au ras'''),
 ('+ cloison() + marche() + joints()\n', '+ cloison() + marche() + panneau_fixe() + joints()\n'),
]
