"""Niveau de detail intermediaire du moteur : 6 niveaux au lieu de 5. A lancer apres integre3.py.
python integre8_niveau.py [dossier des sources]      par defaut final/src. Chaque remplacement compte ses occurrences."""
import ast, os, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")


class F:
    def __init__(s, n): s.n = n; s.p = os.path.join(D, n); s.t = open(s.p, encoding="utf-8").read().replace("\r\n", "\n"); s.k = 0
    def r(s, a, b, k=1):
        c = s.t.count(a); assert c == k, (s.n, "attendu %d, trouve %d" % (k, c), a[:110]); s.t = s.t.replace(a, b); s.k += k; return s
    def ecrit(s):
        if s.n.endswith(".py"): ast.parse(s.t)
        open(s.p, "w", encoding="utf-8", newline="\n").write(s.t); print("%-28s %d corrections" % (s.n, s.k))


# ================================================================== export
E = F("exporter_moteur.py")
E.r("NIV_M = dict(seuils=(70, 36, 13, 3.5, 0), ", "NIV_M = dict(seuils=(100, 70, 36, 13, 3.5, 0), ")
E.r('''# ecart : distance toleree''', '''# deuxieme niveau du moteur : ce qu'on voit d'environ trois metres reste presque intact, le reste disparait. tol : ecart tolere, en pouces, pour les morceaux bien vus de gauche, bien vus de droite, puis mal vus ; bas : pour les faces
# vues seulement d'en dessous ; precis : pieces a part, avec un second nombre pour les morceaux a petites faces (anneaux fins de la gaine argentee) ; relire : normales reprises sur l'original et reunies sous cet angle (0 : simple lissage) ; bords : contraste a partir duquel le bord
# d'une couleur ne bouge plus
NIV_F = dict(NIV_M, surface=(0, 0), tol=(.05, .09, .2), bas=.4, relire=70, bords=.45, precis=dict(CAISSON_ISOLE=0, BATI_MOTEUR=0, RUBANS_BATI=.03, CAISSON_FERRURES=.03, PLENUM=.025, PLENUM_RACCORD=.025, CONDUIT_ADMISSION=.03, TRESSES=.06, GAINES_ANNELEES=(.045, .022), BOITIERS_DIVERS=.02, BOUCHON_HUILE=.02))
REPRIS, MAX_ECART, PLAT, VISSERIE = [0], 2.5, math.cos(math.radians(12)), .62      # VISSERIE : en dessous de cette taille, en pouces, une piece est toute en lissage
NIV_FP = dict(NIV_P, surface=(0, 1), tol=(.45, .45, .45), bas=.5, relire=0, bords=9, precis=dict(CLOISON_PAREFEU=.08, TUBES_PRELEVEMENT=.12, GAINES_ANTIFEU=.12, DURITES=.12, RAMPES_CARBURANT=.12, FAISCEAUX_CLOISON=.12, CONNECTEURS=.12))      # precis : tuyaux et cables, ronds vus d'en dessous
# niveaux du moteur : degre d'allegement (il decide des noeuds et des pieces gardees), reglages du compartiment, reglages du puits
DEGRES = ((0, NIV_M, NIV_P), (1, NIV_F, NIV_FP), (1, NIV_M, NIV_P), (2, NIV_M, NIV_P), (3, NIV_M, NIV_P), (4, NIV_M, NIV_P))
# ecart : distance toleree''')
E.r('''def partie(nom, garde):
    """Copie d'une piece limitee aux faces choisies."""
    me = SRC[nom].data.copy(); n = bpy.data.objects.new("t_" + nom, me); TMP.objects.link(n); garde_faces(me, garde); return n
''', '''def yeux(cotes, az, el):
    """Points de vue autour du compartiment, a 85, 120 et 165 pouces a tour de role ; angles en degres, az vers le nez, el vers le haut."""
    L = [(c, a, e) for c in cotes for a in np.radians(az) for e in np.radians(el)]; return np.array([(c * (8 + d * math.cos(a) * math.cos(e)), 56 - d * math.sin(a) * math.cos(e), 3 + d * math.sin(e)) for (c, a, e), d in zip(L, (85, 120, 165) * len(L))]) * IN


def vues(noms, k, Y, parmi=None):
    """Ce qu'on voit de chaque face des points Y, portes ouvertes (k=1) ou fermees (k=0) : 3 vue de gauche depuis trois points au moins, 2 de droite depuis trois points au moins, 1 vue moins souvent, 0 jamais vue. noms : {cle de VIS: piece} ; parmi : faces a essayer, celles de VIS par defaut.
    Un point au hasard de la face est essaye pour chaque point de vue ; les voisines d'une face vue ont au moins la classe 1."""
    V, F, n = [], [], 0; h = np.random.default_rng(len(Y)); out = {}; lit = lambda me: (lis(me.vertices, "co", 3).astype(float), lis(me.loops, "vertex_index", 1, np.int32)[tris(me)]); D, G = np.nonzero(Y[:, 0] < 0)[0], np.nonzero(Y[:, 0] > 0)[0]
    for nom, o in SRC.items():
        M = np.array(ouverte(nom, k)); c, f = lit(o.data); V.append(c @ M[:3, :3].T + M[:3, 3]); F.append(f + n); n += len(c)
    t = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist())
    for cle, nom in noms.items():
        me = SRC[nom].data; co, f = lit(me); po = lis(me.loop_triangles, "polygon_index", 1, np.int32); P = co[f]; N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-30)[:, None]; vu = np.zeros(len(me.polygons), np.int8); pol = np.nonzero((parmi or VIS)[cle])[0]
        for d in range(0, len(pol), 3000):
            q = pol[d:d + 3000]; a = np.searchsorted(po, q); T = a[:, None] + (h.random((len(q), len(Y))) * (np.searchsorted(po, q, "right") - a)[:, None]).astype(int); X = np.einsum("pyb,pybd->pyd", h.dirichlet((1, 1, 1), T.shape), P[T]) + N[T] * 3e-5; R = Y[None] - X; s = np.einsum("pyd,pyd->py", R, N[T]) / np.linalg.norm(R, axis=2)
            ordre = [(u[np.argsort(-s[:, u], axis=1)].tolist(), (s[:, u] > .04).sum(1).tolist()) for u in (G, D)]; X, R = X.tolist(), R.tolist()
            for i, p in enumerate(q.tolist()):
                for m, (o, z) in zip((3, 2), ordre):
                    c = 0
                    for y in o[i][:z[i]]:
                        c += t.ray_cast(X[i][y], R[i][y], 2.6)[0] is None
                        if c == 3:
                            break
                    vu[p] = max(vu[p], m if c == 3 else min(c, 1))
                    if c == 3:
                        break
        d = lis(me.polygons, "loop_total", 1, np.int32); p = np.repeat(np.arange(len(d)), d); v = lis(me.loops, "vertex_index", 1, np.int32); a = np.zeros(len(co), bool); a[v[vu[p] > 0]] = True; b = np.zeros(len(d), np.int8); b[p[a[v]]] = 1; out[cle] = np.maximum(vu, b)
    return out


def classes_vues():
    """Classe de chaque face du compartiment, portes ouvertes : 0 jamais vue, 1 vue seulement d'en dessous (puits de train), 2 mal vue, 3 bien vue de droite, 4 bien vue de gauche. Pour MOTEUR_PUITS, portes fermees : 0 ou 2.
    Le calcul est garde dans le cache, avec la meme signature que les faces cachees."""
    f = os.path.join(CACHE, "vues_moteur.npz") if CACHE else None; v = None; aire = {n: lis(o.data.polygons, "area", 1) / IN ** 2 for n, o in SRC.items()}
    if f and os.path.exists(f):
        z = np.load(f); v = {n: z[n] for n in z.files if n != "signature"} if str(z["signature"]) == "v3" + sign else None
    if v is None:
        v = {}; A, B = (1, -1), (1,)
        for k, noms, y, z in ((1, {n: n for n, o in SRC.items() if o["groupe"] != "CAPOT"}, yeux(A, range(-70, 71, 14), (-18, -6, 4, 12, 20, 30, 45, 62)), yeux(A, range(-63, 64, 14), (-12, -1, 8, 16, 25, 37, 53))),
                              (0, {n: n[6:] for n in VIS if n.startswith("puits:")}, np.vstack([yeux(A, range(-80, 81, 20), (-80, -60, -40, -20, -5, 10)), yeux(B, (90, -90), (-60, -40, -20, 0))]), yeux(A, range(-70, 71, 20), (-70, -50, -30, -12, 2)))):
            a = vues(noms, k, y); b = vues(noms, k, np.vstack([y, z, y, z]), {n: VIS[n] & (a[n] == 0) & (aire[p] > .05) & (aire[p] < .5) for n, p in noms.items()}); v.update({n: np.maximum(a[n], b[n]) for n in a})     # deuxieme passe, plus serree, pour les faces moyennes pas encore vues : elles se montrent parfois entre deux tubes
        if f:
            np.savez_compressed(f, signature="v3" + sign, **v)
    for n in [n for n in v if ":" not in n]:
        v[n] = np.where(v[n] > 0, v[n] + 1, v.get("puits:" + n, v[n]) > 0)
        if n in OUVERTURES + ["GRILLE_ENTREE", "ARBRE_HELICE", "BOUCHON_HUILE"]:      # vues de face ou de l'arriere, ou mobiles : tout est garde
            v[n] = np.maximum(v[n], 3)
    v["GAINES_ANNELEES"] = np.maximum(v["GAINES_ANNELEES"], 1)                        # gaine gardee entiere : sans le capot (TBM960_MOTEUR_TOUJOURS_VISIBLE), c'etait le seul trou qui se voyait
    for n in v:                                              # une grande face peut n'etre vue que par un coin : elle est gardee, elle coute peu et evite un trou
        v[n] = np.where((v[n] == 0) & (aire[n.split(":")[-1]] >= .5), 2, v[n])
    return {n: (c > 0) * 2 if ":" in n else c for n, c in v.items()}


def couches(jeu=.12, pres=.05):
    """Morceaux minces poses a moins de jeu pouce d'une autre surface. Pour chaque sommet, de quel cote l'ecarter : le dessus s'eloigne de ce qui le porte, d'une fois pour une bague sur une gaine, de deux pour une bande posee sur cette bague ;
    le pied et tout le reste ne bougent pas. Puis, un booleen par sommet, les morceaux qu'une tole frole par-dessus, a moins de pres pouce : ils ne s'ecartent pas, ils la perceraient."""
    L = [n for n, o in SRC.items() if o["groupe"] != "CAPOT"]; V, F, K, N, n, de = [], [], [], [], 0, {}
    for nom in L:
        me = SRC[nom].data; v = lis(me.vertices, "co", 3).astype(float); f = lis(me.loops, "vertex_index", 1, np.int32)[tris(me)]; P = v[f]; m = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); de[nom] = composantes(me) + n; V.append(v); F.append(f + n); K.append(de[nom][f[:, 0]]); N.append(m); n += len(v)
    V, F, K, N = np.vstack(V), np.vstack(F), np.concatenate(K), np.vstack(N); a = np.linalg.norm(N, axis=1); N /= np.maximum(a, 1e-30)[:, None]; G = V[F].mean(1); t = BVHTree.FromPolygons(V.tolist(), F.tolist())
    c = np.concatenate([VU[nom][lis(SRC[nom].data.loop_triangles, "polygon_index", 1, np.int32)] for nom in L]); k = np.concatenate([de[nom] for nom in L]); lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); np.minimum.at(lo, k, V); np.maximum.at(hi, k, V)
    juge = c > np.where((np.bincount(K, a * (c > 2), n) > .1 * np.bincount(K, a * (c > 1), n)) & (np.linalg.norm(hi - lo, axis=1) > VISSERIE * IN), 2, 1)[K]; j = np.nonzero(c > 1)[0]; bas, haut = np.full((2, len(j)), -1)      # un morceau est juge sur ses faces bien vues s'il en a, une vis sur toutes
    for i, q in enumerate(j):
        m = Vector(N[q]); reste = jeu * IN; x = Vector(G[q]) - m * 2e-5
        for _ in range(4):                                   # traverse les parois du morceau lui-meme
            h = t.ray_cast(x, -m, reste)
            if h[0] is None:
                break
            if K[h[2]] != K[q] and N[h[2]] @ N[q] > .7:
                bas[i] = K[h[2]]; break
            reste -= h[3] + 2e-5; x = h[0] - m * 2e-5
            if reste <= 0:
                break
        h = t.ray_cast(Vector(G[q]) + m * 2e-5, m, pres * IN)
        if h[0] is not None and K[h[2]] != K[q]:
            haut[i] = K[h[2]]
    k, a, s = K[j], a[j], a[j] * juge[j]; part = lambda m: np.bincount(k, s * m, n) / np.maximum(np.bincount(k, s, n), 1e-30); mince = part(bas >= 0) > .5; rang = mince * (1 + (part((bas >= 0) & mince[bas]) > .5))
    b = np.nonzero(bas >= 0)[0]; u, q = np.unique(k[b].astype(np.int64) * n + bas[b], return_inverse=True); o = np.argsort(np.bincount(q, s[b])); appui = np.full(n, -1); appui[u[o] // n] = u[o] % n      # ce qui porte chaque morceau : son plus grand appui
    coince = mince & (part((haut >= 0) & ~mince[haut] & (haut != appui[k])) > .05); rang[coince] = 0
    d = np.zeros((n, 3)); np.add.at(d, F[j[b]].ravel(), np.repeat(N[j[b]] * a[b, None], 3, 0)); k = np.concatenate([de[nom] for nom in L]); d *= (rang[k] / np.maximum(np.linalg.norm(d, axis=1), 1e-30))[:, None]; o = np.cumsum([0] + [len(de[nom]) for nom in L])
    return {nom: d[i:i + len(de[nom])] for nom, i in zip(L, o)}, {nom: coince[de[nom]] for nom in L}


def partie(nom, garde, vu=None, gonfle=0):
    """Copie d'une piece limitee aux faces choisies. vu : classe de chaque face, gardee dans l'attribut du meme nom ; gonfle : le dessus des couches minces s'ecarte de tant de pouces, ou du double, de ce qu'elles couvrent, qui percerait une fois allege."""
    me = SRC[nom].data.copy(); n = bpy.data.objects.new("t_" + nom, me); TMP.objects.link(n)
    if vu is not None:
        me.attributes.new("vu", "INT", "FACE").data.foreach_set("value", vu.astype(np.int32)); c, m = lis(me.vertices, "co", 3), COUCHE[nom]; c += m * np.minimum(gonfle, .1 / np.maximum(np.linalg.norm(m, axis=1), 1))[:, None] * IN; me.vertices.foreach_set("co", c.ravel()); me.update()
    garde_faces(me, garde); return n
''')
E.r('''def sans_nuls(me):
''', '''def classe(me, morceau=False):
    """Classe de vue de chaque face ; avec morceau, numero du morceau connexe d'origine, que l'allegement ne change pas."""
    a = np.zeros(len(me.polygons), np.int32); me.attributes["vu"].data.foreach_get("value", a); return a >> 3 if morceau else a & 7


def numerote(me):
    """Ajoute a l'attribut de vue le numero de morceau connexe de chaque face."""
    v = lis(me.loops, "vertex_index", 1, np.int32)[lis(me.polygons, "loop_start", 1, np.int32)]; k = np.unique(composantes(me)[v], return_inverse=True)[1].ravel() if len(v) else v; me.attributes["vu"].data.foreach_set("value", (classe(me) + 8 * k).astype(np.int32))


def case(k):
    """Decalage du morceau numero k : chacun est mesure et relu dans sa propre case, a deux metres des autres."""
    return 2.0 * np.stack([k % 16, k // 16 % 16, k // 256], 1)


def arbre_cases(me):
    """Arbre des triangles, chaque morceau dans sa case : deux plaques posees l'une sur l'autre ne se confondent pas."""
    P = coins(me)[3] + case(classe(me, True)[lis(me.loop_triangles, "polygon_index", 1, np.int32)])[:, None]; return BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(3 * len(P)).reshape(-1, 3).tolist())


class Original:
    """La piece avant allegement, interrogee morceau par morceau : une bague posee sur une gaine n'en prend ni les normales ni la couleur."""
    def __init__(s, me):
        s.me = me; s.T, s.v, s.co, s.P, s.f, _ = coins(me); s.t = arbre_cases(me)

    def cherche(s, X, k):
        """Pour chaque point X du morceau k : triangle le plus proche, et place dans ce triangle (coordonnees barycentriques)."""
        d = case(k); z = [s.t.find_nearest(Vector(x))[:3:2] for x in (X + d).tolist()]; h = np.array([x[1] for x in z]); X = np.array([x[0] for x in z]) - d; A = s.P[h, 0]; x, y, w = s.P[h, 1] - A, s.P[h, 2] - A, X - A
        xx, xy, yy, wx, wy = [(i * j).sum(1) for i, j in ((x, x), (x, y), (y, y), (w, x), (w, y))]; e = np.maximum(xx * yy - xy * xy, 1e-30); u, v = (yy * wx - xy * wy) / e, (xx * wy - xy * wx) / e; return h, np.stack([1 - u - v, u, v], 1).clip(0, 1)


def coins(me):
    """Triangles : boucle et sommet de chaque coin, positions des sommets, positions des coins, normale et aire double de chaque triangle."""
    T = tris(me); v = lis(me.loops, "vertex_index", 1, np.int32); c = lis(me.vertices, "co", 3); P = c[v[T]].astype(float); f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.linalg.norm(f, axis=1); return T.ravel(), v[T].ravel(), c, P, f / np.maximum(a, 1e-30)[:, None], a


def tire(me, k):
    """Points au hasard sur la surface (au plus k) et sommets (au plus k), chacun dans la case de son morceau : d'abord ceux des faces vues d'en dessous seulement, puis les autres."""
    h = np.random.default_rng(7); co = lis(me.vertices, "co", 3).astype(float); F = lis(me.loops, "vertex_index", 1, np.int32)[tris(me)]; i = lis(me.loop_triangles, "polygon_index", 1, np.int32); c, d = classe(me)[i], case(classe(me, True)[i]); P = co[F]; a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) + 1e-12; P += d[:, None]; co[F] = P; out = []
    for j in (np.nonzero(c < 2)[0], np.nonzero(c > 1)[0]):
        m = min(k, 3 * len(j)); v = np.unique(F[j]); out.append(np.vstack([np.einsum("kb,kbd->kd", h.dirichlet((1, 1, 1), m), P[h.choice(j, m, p=a[j] / a[j].sum())]), co[h.choice(v, min(len(v), k), replace=False)]]) if m else co[:0])
    return out


def teintes(cote=1024):
    """Couleur des deux atlas du moteur, reduite."""
    out = {}
    for l, n in (("M", "TBM960_MOTEUR"), ("N", "TBM960_ALENTOUR")):
        im = bpy.data.images.load(os.path.join(PROJET, "texture", n + "_ALBD.png")); im.scale(cote, cote); a = np.zeros(cote * cote * 4, np.float32); im.pixels.foreach_get(a); out[l] = a.reshape(cote, cote, 4)[..., :3].copy(); bpy.data.images.remove(im)
    return out


def frontieres(me, l, ecart):
    """Sommets ou deux couleurs se touchent : bord d'une bande peinte, d'une bague, d'une etiquette. Les deplacer melangerait les couleurs."""
    f = np.zeros(len(me.vertices), bool)
    if l in TEINTE and len(me.polygons):
        T = tris(me); u = uvs(me)[T]; u = u + .3 * (u.mean(1)[:, None] - u); n = len(TEINTE[l]); p = np.clip((u * n).astype(int), 0, n - 1); c = TEINTE[l][p[..., 1], p[..., 0]].reshape(-1, 3); v = lis(me.loops, "vertex_index", 1, np.int32)[T].ravel(); a, b = np.full((len(f), 3), 9.), np.full((len(f), 3), -9.); np.minimum.at(a, v, c); np.maximum.at(b, v, c); f = (b - a).max(1) > ecart
    return f


def allege_fin(x, l, bas, tol, relire, bords):
    """Allege d'abord les faces vues d'en dessous seulement, les autres restant bloquees, puis le tout : 99 points sur 100 restent a moins de bas ou de tol pouces de l'original, aucun a plus de MAX_ECART fois autant."""
    numerote(x.data); R = x.data.copy(); A0, P0 = arbre_cases(R), tire(R, 900); fait = False; pres = lambda P, t, d: not len(P) or (lambda e: np.percentile(e, 99) <= d and e.max() <= MAX_ECART * d)(np.array([t.find_nearest(Vector(p))[3] for p in P.tolist()]) / IN)
    for s, d in ((0, (bas, 1)), (1, (1.5 * bas, tol))):
        me = x.data; c = classe(me); n = len(tris(me))
        if n < 8 or not d[s] or not ((c < 2) if s == 0 else (c > 1)).any():
            continue
        libre = ~frontieres(me, l, bords); a, b, bon = 0, int(math.log(n / 4) / math.log(1.25)) + 1, None
        if s == 0:
            libre[lis(me.loops, "vertex_index", 1, np.int32)[np.repeat(c > 1, lis(me.polygons, "loop_total", 1, np.int32))]] = False
        if not libre.any():                                  # un groupe de sommets vide serait ignore, et tout serait allege
            continue
        while b - a > 1:
            m = (a + b) // 2; y = bpy.data.objects.new("t_essai", me.copy()); TMP.objects.link(y); e = y.modifiers.new("d", "DECIMATE"); e.ratio = .8 ** m; e.use_collapse_triangulate = True
            if not libre.all():
                y.vertex_groups.new(name="libre").add(np.nonzero(libre)[0].tolist(), 1.0, "REPLACE"); e.vertex_group = "libre"; e.vertex_group_factor = 1
            applique(y); y.vertex_groups.clear()
            if len(y.data.polygons) > 1 and all(pres(P, t, k) for L, t in ((P0, arbre_cases(y.data)), (tire(y.data, 450), A0)) for P, k in zip(L[:s + 1], d)):
                a, bon, y = m, y, bon
            else:
                b = m
            if y:
                z = y.data; bpy.data.objects.remove(y); bpy.data.meshes.remove(z)
        if bon:
            x.data = bon.data; bpy.data.objects.remove(bon); fait = True
    if fait:
        O = Original(R)
        if relire:
            renormale(x.data, O, relire)
        else:
            adoucit(x.data, LISSE); w = x.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; applique(x)
        if l not in "GW" and len(x.data.polygons):
            ABIMES[0] += MASQUE[l].repare(x.data, PPI[l]); REPRIS[0] += recolore(x.data, O, l)
    bpy.data.meshes.remove(R)


def recolore(me, O, l):
    """Une facette allegee dont les UV tombent dans un autre ilot de l'atlas en prend la couleur. Chaque facette est comparee a l'original O en sept points ; la ou il est uni et d'une autre teinte, elle en reprend la couleur."""
    if l not in TEINTE:
        return 0
    C = TEINTE[l]; n = len(C); teinte = lambda u: C[np.clip((u[..., 1] * n).astype(int), 0, n - 1), np.clip((u[..., 0] * n).astype(int), 0, n - 1)]; T = tris(me); P = lis(me.vertices, "co", 3).astype(float)[lis(me.loops, "vertex_index", 1, np.int32)[T]]; U = uvs(me); k = classe(me, True)[lis(me.loop_triangles, "polygon_index", 1, np.int32)]
    b = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (4, 4, 1), (1, 4, 4), (4, 1, 4)], float); b /= b.sum(1, keepdims=True); h, W = O.cherche(np.einsum("sb,kbd->ksd", b, P).reshape(-1, 3), np.repeat(k, len(b))); u = np.einsum("kb,kbd->kd", W, uvs(O.me)[O.T.reshape(-1, 3)][h]).reshape(-1, len(b), 2)
    juste, vue = teinte(u), teinte(np.einsum("sb,kbd->ksd", b, U[T])); k = np.nonzero((np.ptp(juste, axis=1).max(1) < .15) & (np.abs(vue - juste).max(2).mean(1) > .15))[0]
    if len(k):
        U[T[k]] = u[k, :1] + np.array([(0, 0), (.6, 0), (0, .6)]) / n; ecrit_uv(me, U)
    return len(k)


def renormale(me, O, angle, retrait=.2):
    """Normales de l'original O. Un coin pose sur un sommet d'origine y reprend la normale de la face d'origine orientee comme la sienne, a 20 degres pres. Ailleurs, la normale est lue un peu en retrait du coin,
    ou au milieu si l'original y est plat. Autour d'un sommet, celles qui different de moins de angle degres sont reunies : la plus grande face l'emporte, une tole plane le reste."""
    T, v, c, P, f, a = coins(me); g = np.repeat(f, 3, 0); N = np.zeros((len(T), 3)); km = classe(me, True)[lis(me.loop_triangles, "polygon_index", 1, np.int32)]; nr = np.zeros(len(O.me.loops) * 3, np.float32); O.me.corner_normals.foreach_get("vector", nr); nr = nr.reshape(-1, 3).astype(float)[O.T]
    k = np.unique(np.vstack([O.co, c]), axis=0, return_inverse=True)[1].ravel(); kR, kM = k[O.v], k[len(O.co) + v]; o = np.argsort(kR, kind="stable"); d, e = np.searchsorted(kR[o], kM), np.searchsorted(kR[o], kM, "right"); fixe = e > d      # coins de l'original au meme endroit
    q = np.nonzero(fixe)[0]; nb = (e - d)[q]; r = np.repeat(np.arange(len(q)), nb); m = o[np.repeat(d[q], nb) + np.arange(nb.sum()) - np.repeat(np.cumsum(nb) - nb, nb)]; s = np.einsum("kd,kd->k", g[q][r], O.f[m // 3]); u = np.lexsort((-s, r)); u = u[np.unique(r[u], return_index=True)[1]] if len(u) else u; b = s[u] > .94; N[q[b]] = nr[m[u[b]]]; fixe[q[~b]] = False      # face d'origine trop inclinee (chanfrein efface) : normale lue en retrait
    q = np.nonzero(~fixe)[0]
    if len(q):
        def lit(X, face, k):                                 # normales de l'original aux points les plus proches de X ; la facette elle-meme s'il regarde ailleurs
            h, W = O.cherche(X, k); n = np.einsum("kb,kbd->kd", W, nr.reshape(-1, 3, 3)[h]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; m = (n * face).sum(1) < .25; n[m] = face[m]; return n
        N[q] = lit((P + retrait * (P.mean(1)[:, None] - P)).reshape(-1, 3)[q], g[q], km[q // 3])
        k = np.unique(q // 3); b = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (9, 9, 2), (2, 9, 9), (9, 2, 9), (3, 1, 1), (1, 3, 1), (1, 1, 3)], float); b /= b.sum(1, keepdims=True); n = lit(np.einsum("sb,kbd->ksd", b, P[k]).reshape(-1, 3), np.repeat(f[k], len(b), 0), np.repeat(km[k], len(b))).reshape(len(k), len(b), 3)
        m = n @ n.transpose(0, 2, 1) > math.cos(math.radians(8)); j = m.sum(2).argmax(1); m = m[np.arange(len(k)), j]; n = (n * m[..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None]; u = np.full(len(T) // 3, -1); u[k[m.sum(1) >= 6]] = np.nonzero(m.sum(1) >= 6)[0]; j = u[q // 3]; m = (j >= 0) & ((n[j] * N[q]).sum(1) < PLAT); N[q[m]] = n[j[m]]        # facette posee sur une face plane : elle le reste, meme si son bord a mange un chanfrein
    w = np.repeat(a, 3) ** 3; o = q[np.argsort(v[q], kind="stable")]; b = np.nonzero(np.diff(v[o], prepend=-1, append=-2))[0]; L = np.zeros((len(me.loops), 3)); L[T] = N; of = np.nonzero(fixe)[0]; of = of[np.argsort(v[of], kind="stable")]; vf = v[of]
    k = composantes(me); lo, hi = np.full((len(k), 3), 9.0), np.full((len(k), 3), -9.0); np.minimum.at(lo, k, c); np.maximum.at(hi, k, c); co = np.where(np.linalg.norm(hi - lo, axis=1)[k] < VISSERIE * IN, -.5, math.cos(math.radians(angle)))
    for i, j in zip(b[:-1], b[1:]):
        reste = o[i:j]; z = v[reste[0]]; d, e = np.searchsorted(vf, (z, z + 1))
        if e > d:                                            # d'abord les normales d'origine deja posees sur ce sommet
            F = N[of[d:e]]; s = N[reste] @ F.T; m = s.max(1) > .8; L[T[reste[m]]] = F[s[m].argmax(1)]; reste = reste[~m]
        reste = reste[np.argsort(-w[reste])]
        while len(reste):
            m = N[reste] @ N[reste[0]] > co[z]; e = reste[m]; s = w[e] @ N[e]; L[T[e]] = s / max(np.linalg.norm(s), 1e-9); reste = reste[~m]
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set(L.tolist()); me.update()


def sans_nuls(me):
''')
E.r('''def morceau(nom, q, niv):
''', '''def morceau(nom, q, niv, faces=None, tol=None):
''')
E.r('''    vis = VIS[nom]; nom = nom.split(":")[-1]; o = SRC[nom]; l = o["atlas"]; n = partie(nom, vis); me = n.data
''', '''    if faces is None and "tol" in niv:                       # deuxieme niveau : la finesse depend de ce qu'on voit de chaque morceau connexe
        me = SRC[nom.split(":")[-1]].data; c = VU[nom]; k = composantes(me)[lis(me.loops, "vertex_index", 1, np.int32)[lis(me.polygons, "loop_start", 1, np.int32)]]; a = lis(me.polygons, "area", 1) * VIS[nom]; n = len(me.vertices); f = VIS[nom] & (c > 0)
        s = np.bincount(k, a * (c > 1), n); g, d = ((np.bincount(k, a * (c >= i), n) > .3 * s)[k] for i in (4, 3)); g |= COINCE[nom.split(":")[-1]][k]; p = niv["precis"].get(nom.split(":")[-1], 9); p, u = p if type(p) is tuple else (p, p)
        fin = (np.bincount(k, lis(me.polygons, "area", 1), n) < .025 * IN ** 2 * np.bincount(k, minlength=n))[k] & (u < p); return [x for m, t in zip((f & g, f & d & ~g, f & ~d & ~g), niv["tol"]) for h, e in ((m & ~fin, p), (m & fin, u)) if h.any() for x in morceau(nom, q, niv, h, min(t, e))]
    vis = VIS[nom] if faces is None else faces; vu = None if tol is None else VU[nom]; nom = nom.split(":")[-1]; o = SRC[nom]; l = o["atlas"]; n = partie(nom, vis, vu, min(.1, .6 * tol) if tol else 0); me = n.data
''')
E.r('''    sans_petits(me, niv["petit"][q] * (.6 if l == "I" else 1), niv["surface"][q]);''', '''    sans_petits(me, niv["petit"][q] * (.6 if l == "I" else 1) if tol is None else min(niv["petit"][q], 3 * tol), niv["surface"][q]);''')
E.r('''        tol = niv["ecart"][q]''', '''        if vu is not None:
            allege_fin(x, l, niv["bas"], tol, niv["relire"], niv["bords"]); x.data.attributes.remove(x.data.attributes["vu"]); sans_nuls(x.data); continue
        tol = niv["ecart"][q]''')
E.r('''for q in range(5):
    SUF = "" if q == 0 else "_L%d" % q; coll = bpy.data.collections.new("TBM960_MOTEUR_LOD%d" % q); SC.collection.children.link(coll); bilan.append(dict(modele="MOTEUR", niveau=q)); ABIMES[0] = 0
''', '''VU, TEINTE = classes_vues(), teintes(); COUCHE, COINCE = couches(); print("faces vues de trois metres : %.0f s" % (time.time() - T0), flush=True)
for rang, (q, NM, NP) in enumerate(DEGRES):
    SUF = "" if rang == 0 else "_L%d" % rang; coll = bpy.data.collections.new("TBM960_MOTEUR_LOD%d" % rang); SC.collection.children.link(coll); bilan.append(dict(modele="MOTEUR", niveau=rang)); ABIMES[0] = 0
''')
E.r('''"MOTEUR_ENSEMBLE", coll, C, Matrix(), q, NIV_M); vide("BOUCHON_HUILE", coll, C, AR.bouchon(), .05); print("MOTEUR LOD4 : %d triangles" % bilan[-1]["MOTEUR_ENSEMBLE"]); continue
''', '''"MOTEUR_ENSEMBLE", coll, C, Matrix(), q, NM); vide("BOUCHON_HUILE", coll, C, AR.bouchon(), .05); print("MOTEUR LOD%d : %d triangles" % (rang, bilan[-1]["MOTEUR_ENSEMBLE"])); continue
''')
E.r('''            groupe(l, n, coll, C, Matrix(), q, NIV_M)
''', '''            groupe(l, n, coll, C, Matrix(), q, NM)
''')
E.r('''"MOTEUR_ENSEMBLE", coll, C, Matrix(), q, NIV_M)
    groupe(OUVERTURES, "MOTEUR_OUVERTURES", coll, R, Matrix(), q, NIV_M)
''', '''"MOTEUR_ENSEMBLE", coll, C, Matrix(), q, NM)
    groupe(OUVERTURES, "MOTEUR_OUVERTURES", coll, R, Matrix(), q, NM)
''')
E.r('''"MOTEUR_PUITS", coll, Pu, Matrix(), q, NIV_P, numero=True)
''', '''"MOTEUR_PUITS", coll, Pu, Matrix(), q, NP, numero=True)
''')
E.r('''groupe(["ARBRE_HELICE"], "ARBRE_HELICE_MESH", coll, A, MZ.inverted(), q, NIV_M)
''', '''groupe(["ARBRE_HELICE"], "ARBRE_HELICE_MESH", coll, A, MZ.inverted(), q, NM)
''')
E.r('''"BOUCHON_HUILE_MESH", coll, B, Bm.inverted(), q, NIV_M)
''', '''"BOUCHON_HUILE_MESH", coll, B, Bm.inverted(), q, NM)
''')
E.r('''    print("MOTEUR LOD%d : %d triangles, %d UV repares, %.0f s" % (q, sum(v for v in bilan[-1].values() if type(v) is int) - q, ABIMES[0], time.time() - T0), flush=True)
''', '''    print("MOTEUR LOD%d : %d triangles, %d UV repares, %d couleurs relues, %.0f s" % (rang, sum(v for v in bilan[-1].values() if type(v) is int) - rang, ABIMES[0], REPRIS[0], time.time() - T0), flush=True); REPRIS[0] = 0
''')

# ================================================================== controle
V = F("verifier_export_moteur.py")
V.r('''loin = dernier or (mod == "MOTEUR" and k > 2)''', '''loin = dernier or (mod == "MOTEUR" and k >= len(L) - 2)''')
V.r('''            if k < 2: dit("ATTACH_POINT_Oil_Dipstick" in g.id''', '''            if k < len(L) - 3: dit("ATTACH_POINT_Oil_Dipstick" in g.id''')

for f in (E, V): f.ecrit()                                  # ecrit seulement si tous les remplacements ont trouve leur compte
