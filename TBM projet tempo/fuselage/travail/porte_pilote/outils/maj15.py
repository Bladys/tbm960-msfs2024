from rempl import rempl
t = open("blocs/60_champs.py", encoding="utf8").read()
i = t.index("def garnitures(quoi=")
t = t[:i] + '''def cache_haut(P):
    """points des faces cachees de la garniture claire : dos contre le caisson, dessous de la peau d'embrasure et collerette, tranche contre la partie foncee"""
    r = REL(P); d, w = r[2], r[4]; ch, fa, dos = tronc(r, True); q = paroi(r); g = np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - r[9]) - .573 * w + .819 * d, 1.22 - w), -q - .20); l = .0175 - vers_clair(P, r)
    return ((np.abs(dos) < .05) | (np.abs(g) < .05) | (np.abs(l) < .05)) & (np.minimum(np.minimum(np.abs(ch), np.abs(fa)), np.abs(q)) > .05)


def soin_haut(P):
    """points a garder : fentes des penes, de la poignee de maintien et de l'air, bord contre la partie foncee"""
    r = REL(P); ch, fa, dos = tronc(r, True); q = paroi(r); n, h = f_poignee(P, r, ch); m = np.minimum(np.abs(h), np.abs(fente_air(P, q))); l = .0175 - vers_clair(P, r)
    for g in TROUS_HAUT: m = np.minimum(m, np.abs(g(P)))
    return (m < .05) | ((np.abs(l) < .06) & (np.minimum(np.abs(ch), np.abs(fa)) < .10))


def cache_bas(P):
    r = REL(P); ch, fa, dos = tronc(r, False); x, y, a = P.T; b = np.zeros(len(P), bool)
    for o, R_ in ((MV.BOUTON, .62), (MV.INT, .935)): b |= (np.hypot(y - o[1], a - o[2]) < R_ + .04) & (x > x_fond(a) + .05)
    return b | (f_acc(P) < -.03) | (((np.abs(dos) < .05) | (np.abs(.0175 + vers_clair(P, r)) < .05)) & (np.minimum(np.abs(ch), np.abs(fa)) > .05))


def soin_bas(P):
    r = REL(P); ch, fa, dos = tronc(r, False); m = np.full(len(P), 9.0)
    for g in TROUS_BAS: m = np.minimum(m, np.abs(g(P)))
    return (m < .05) | ((np.abs(.0175 + vers_clair(P, r)) < .06) & (np.minimum(np.abs(ch), np.abs(fa)) < .10))


def cache_acc(P): return (f_bas(P) < -.03) | (np.abs(P[:, 0] - x_fond(P[:, 2]) - .14) < .04)


def soin_acc(P):
    m = np.full(len(P), 9.0)
    for g in TROUS_ACC: m = np.minimum(m, np.abs(g(P)))
    return m < .05


def coule_(f, lo, hi, nom, tri, fin, cachee, soin, pas=.075, part=(.09, .16)):
    """Comme C.coule, avec une reduction en trois passes : d'abord les faces cachees, puis les grandes faces vues, enfin le tout. part : parts du budget laissees aux faces cachees, puis aux details."""
    t0 = time.time(); V, F_ = C.maille(f, lo, hi, pas); n0 = len(F_); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F_.tolist()); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)

    def lit():
        me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); return V.reshape(-1, 3), F_.reshape(-1, 3)

    def passe(libre, but):
        n = len(o.data.polygons); m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(but / n, 1.0); m.use_collapse_triangulate = True
        if libre is not None: o.vertex_groups.clear(); o.vertex_groups.new(name="w").add(np.nonzero(libre)[0].tolist(), 1.0, "REPLACE"); m.vertex_group = "w"; m.vertex_group_factor = 1.0
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); v = o.data; o.data = m2; bpy.data.meshes.remove(v); o.vertex_groups.clear()
    k = C._par_paquets(cachee, V); h = k[F_].all(1).sum(); passe(k, n0 - h + part[0] * tri); n1 = len(o.data.polygons)
    V, F_ = lit(); s = C._par_paquets(soin, V); h = s[F_].any(1).sum(); passe(~s, h + (1 - part[1]) * tri); n2 = len(o.data.polygons); passe(None, tri); me = o.data; me.name = nom
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); V, F_ = lit(); V = C._projette(f, V, 2, .02); k = cachee(V)
    W_ = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER; me.vertices.foreach_set("co", (V @ W_[:3, :3].T + W_[:3, 3]).ravel()); me.materials.clear(); me.materials.append(matiere(fin)); me.polygons.foreach_set("material_index", [0] * len(F_)); me.polygons.foreach_set("use_smooth", [True] * len(F_)); me.update()
    D = (C.DIRECTIONS / np.linalg.norm(C.DIRECTIONS, axis=1, keepdims=True)) @ (W_[:3, :3] / IN).T; ni = C._depliage(o, D); o["normales"] = "champ"; o.name = nom; print("   coule %-22s %d -> %d -> %d -> %d triangles, dont %d caches, %d ilots, %.1f s" % (nom, n0, n1, n2, len(F_), k[F_].all(1).sum(), ni, time.time() - t0), flush=True); return o


''' + t[i:]
for a, b in (('C.coule(f_haut, (15.2, 3.9, -146.6), (25.9, 28.8, -113.4), "PP_GARNITURE_HAUT", tri[0], "garniture_claire", None, .075)', 'coule_(f_haut, (15.2, 3.9, -146.6), (25.9, 28.8, -113.4), "PP_GARNITURE_HAUT", tri[0], "garniture_claire", cache_haut, soin_haut)'),
             ('C.coule(f_bas, (19.6, -11.4, -145.6), (25.9, 11.2, -113.0), "PP_GARNITURE_BAS", tri[1], "garniture_noire", None, .075)', 'coule_(f_bas, (19.6, -11.4, -145.6), (25.9, 11.2, -113.0), "PP_GARNITURE_BAS", tri[1], "garniture_noire", cache_bas, soin_bas)'),
             ('C.coule(f_acc, (19.4, .4, -142.2), (24.9, 7.8, -115.8), "PP_ACCOUDOIR", tri[2], "cuir_noir", None, .07)', 'coule_(f_acc, (19.4, .4, -142.2), (24.9, 7.8, -115.8), "PP_ACCOUDOIR", tri[2], "cuir_noir", cache_acc, soin_acc, .07, (.08, .12))')):
    assert t.count(a) == 1, a[:60]; t = t.replace(a, b)
compile(t, "60", "exec"); open("blocs/60_champs.py", "w", encoding="utf8", newline="\n").write(t)
t = open("blocs/10_base.py", encoding="utf8").read()
a = "import os, math\n"; assert t.count(a) == 1; t = t.replace(a, "import os, math, time\n")
open("blocs/10_base.py", "w", encoding="utf8", newline="\n").write(t)
# rayon du conge du coin : petit a la crete, plus grand a la levre
rempl("50_relief.py", [("for c, n, m, v, p in COIN); return -i2(-a, -b, R_COIN)", "for c, n, m, v, p in COIN); return -i2(-a, -b, r_coin(h))"), ("def coin_v(q, h):", '''def r_coin(h):
    """rayon du conge : .6 in de la crete a l'arete de l'appui, ou la photo t980_pilote_z montre un coin vif, 1,3 in vers la levre, pour couvrir l'encadrement de la glace"""
    return .60 + .70 * lisse_(-h, 0.0, 1.1)


def coin_v(q, h):'''), ("; R_COIN = 1.2\n", "\n")])
rempl("70_details.py", [("c0 @ n0 + m0 + v0 * h - R_COIN * math.hypot(1, v0), c1 @ n1 + m1 + v1 * h - R_COIN * math.hypot(1, v1)", "c0 @ n0 + m0 + v0 * h - r_coin(h) * math.hypot(1, v0), c1 @ n1 + m1 + v1 * h - r_coin(h) * math.hypot(1, v1)")])
print("ok")
