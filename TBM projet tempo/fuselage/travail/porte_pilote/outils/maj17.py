from rempl import rempl
t = open("blocs/60_champs.py", encoding="utf8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
# champs : nu = 1 sans les fentes, nu = 2 sans la limite clair / fonce non plus
r('''def f_haut(P, nu=False):
    """garniture claire ; nu : sans ses fentes"""''', '''def f_haut(P, nu=0):
    """garniture claire ; nu = 1 : sans ses fentes ; nu = 2 : sans la coupe de la limite clair / fonce non plus"""''')
r("f = i2(np.maximum(f, dos), .0175 - vers_clair(P, r), .05)\n    for g in (() if nu else TROUS_HAUT)", "f = np.maximum(f, dos); f = f if nu == 2 else i2(f, .0175 - vers_clair(P, r), .05)\n    for g in (() if nu else TROUS_HAUT)")
r("def f_bas(P, nu=False):\n", "def f_bas(P, nu=0):\n"); r("f = np.maximum(f, dos); f = i2(f, .0175 + vers_clair(P, r), .05); f = i2(f, -f_creux(P), .13)", "f = np.maximum(f, dos); f = f if nu == 2 else i2(f, .0175 + vers_clair(P, r), .05); f = i2(f, -f_creux(P), .13)")
r("def f_acc(P, nu=False):\n", "def f_acc(P, nu=0):\n")
r("lim_face(a) - .15; h = xf - xh", "lim_face(a) - .03; h = xf - xh")
i = t.index("def cache_haut(P):"); j = t.index("def garnitures(quoi=")
t = t[:i] + '''def cache_haut(P):
    """points des faces cachees de la garniture claire : dos contre le caisson, dessous de la peau d'embrasure et collerette, tranche contre la partie foncee, fond des fentes des penes, qui est double"""
    r = REL(P); d, w = r[2], r[4]; ch, fa, dos = tronc(r, True); q = paroi(r); g = np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - r[9]) - .573 * w + .819 * d, 1.22 - w), -q - .20); l = .0175 - vers_clair(P, r)
    return (((np.abs(dos) < .05) | (np.abs(g) < .05) | (np.abs(l) < .05)) & (np.minimum(np.minimum(np.abs(ch), np.abs(fa)), np.abs(q)) > .05)) | ((creux_de(P, TROUS_HAUT) < .05) & (f_haut(P, 1) < -.07))


def cache_bas(P):
    r = REL(P); ch, fa, dos = tronc(r, False); x, y, a = P.T; b = np.zeros(len(P), bool)
    for o, R_ in ((MV.BOUTON, .62), (MV.INT, .935)): b |= (np.hypot(y - o[1], a - o[2]) < R_ + .04) & (x > x_fond(a) + .05)
    return b | (f_acc(P) < -.03) | (((np.abs(dos) < .05) | (np.abs(.0175 + vers_clair(P, r)) < .05)) & (np.minimum(np.abs(ch), np.abs(fa)) > .05)) | ((creux_de(P, TROUS_BAS) < .05) & (f_bas(P, 1) < -.07))


def cache_acc(P): return (f_bas(P) < -.03) | (np.abs(P[:, 0] - x_fond(P[:, 2]) - .14) < .04) | ((creux_de(P, TROUS_ACC) < .05) & (f_acc(P, 1) < -.07))


def vives(f, clair=0):
    """aretes vives d'une garniture : couples (surface, coupe), pour la limite clair / fonce et pour chaque evidement"""
    L = [(lambda P: f(P, 2), lambda P: .0175 - clair * vers_clair(P, REL(P)))] if clair else []; nu = lambda P: f(P, 1)
    if clair > 0: L += [(nu, lambda P: f_poignee(P, REL(P), np.full(len(P), -9.0))[1]), (nu, lambda P: fente_air(P, paroi(REL(P))))]
    return L + [(nu, g) for g in {f_haut: TROUS_HAUT, f_bas: TROUS_BAS, f_acc: TROUS_ACC}[f]]


def accroche(V, L, t):
    """amene sur l'arete exacte les sommets qui en sont a moins de t : le maillage de la grille y fait des dents ; rend les sommets et leur marque"""
    V = V.copy(); m = np.zeros(len(V), bool)
    for f, g in L:
        k = np.nonzero(np.abs(C._par_paquets(g, V)) < 1.3 * t)[0]; k = k[np.abs(C._par_paquets(f, V[k])) < 1.3 * t] if len(k) else k
        if not len(k): continue
        Q = V[k].copy()
        for _ in range(6):
            a, b, A, B = f(Q), g(Q), C.gradient(f, Q), C.gradient(g, Q); aa, bb, ab = (A * A).sum(1), (B * B).sum(1), (A * B).sum(1); D = np.maximum(aa * bb - ab * ab, 1e-2 * aa * bb + 1e-12)
            Q -= np.clip(((a * bb - b * ab) / D)[:, None] * A + ((b * aa - a * ab) / D)[:, None] * B, -.04, .04)
        ok = (np.linalg.norm(Q - V[k], axis=1) < t) & (np.abs(f(Q)) < .006) & (np.abs(g(Q)) < .006); V[k[ok]] = Q[ok]; m[k[ok]] = True
    return V, m


def coule_(f, lo, hi, nom, tri, fin, cachee, L, pas=.075, part=.09):
    """Comme C.coule, avec les aretes vives calees sur leur ligne exacte et une reduction en deux passes : d'abord les faces cachees, a qui reste la part donnee du budget, puis le tout."""
    t0 = time.time(); V, F_ = C.maille(f, lo, hi, pas); n0 = len(F_); V, m = accroche(V, L, .9 * pas); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F_.tolist()); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)

    def lit():
        me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); return V.reshape(-1, 3), F_.reshape(-1, 3)

    def passe(libre, but):
        n = len(o.data.polygons); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(but / n, 1.0); d.use_collapse_triangulate = True
        if libre is not None: o.vertex_groups.clear(); o.vertex_groups.new(name="w").add(np.nonzero(libre)[0].tolist(), 1.0, "REPLACE"); d.vertex_group = "w"; d.vertex_group_factor = 1.0
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); v = o.data; o.data = m2; bpy.data.meshes.remove(v); o.vertex_groups.clear()
    k = C._par_paquets(cachee, V) & ~m; h = k[F_].all(1).sum(); passe(k, n0 - h + part * tri); n1 = len(o.data.polygons); passe(None, tri); me = o.data; me.name = nom
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); V, F_ = lit(); V2, m2 = accroche(C._projette(f, V, 2, .02), L, .05); k = cachee(V2); V = V2
    W_ = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER; me.vertices.foreach_set("co", (V @ W_[:3, :3].T + W_[:3, 3]).ravel()); me.materials.clear(); me.materials.append(matiere(fin)); me.polygons.foreach_set("material_index", [0] * len(F_)); me.polygons.foreach_set("use_smooth", [True] * len(F_)); me.update()
    D = (C.DIRECTIONS / np.linalg.norm(C.DIRECTIONS, axis=1, keepdims=True)) @ (W_[:3, :3] / IN).T; ni = C._depliage(o, D); o["normales"] = "champ"; o.name = nom
    print("   coule %-22s %d -> %d -> %d triangles, dont %d caches, %d sommets cales sur les aretes puis %d, %d ilots, %.1f s" % (nom, n0, n1, len(F_), k[F_].all(1).sum(), m.sum(), m2.sum(), ni, time.time() - t0), flush=True); return o


''' + t[j:]
r("cache_haut, soin_haut)", "cache_haut, vives(f_haut, 1))"); r("cache_bas, soin_bas)", "cache_bas, vives(f_bas, -1))"); r("cache_acc, soin_acc, .07, (.08, .12))", "cache_acc, vives(f_acc), .07, .08)")
compile(t, "60", "exec"); open("blocs/60_champs.py", "w", encoding="utf8", newline="\n").write(t)
# bague de la fente d'air un peu plus haute, etiquette PULL & TURN sous la limite
rempl("70_details.py", [("((.092, -.150), (.092, .0), (.100, .012), (.116, .016), (.150, .010), (.168, -.014), (.125, -.150))", "((.092, -.150), (.092, .008), (.101, .024), (.118, .030), (.150, .024), (.180, -.016), (.125, -.150))")])
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/dessins_fus_porte_pilote.py"; t = open(f, encoding="utf8").read(); a = "ARC_PULL = dict(nom=\"pp_pull_turn\", "; print(t[t.index("ARC_PULL ="):][:260])
print("ok")
