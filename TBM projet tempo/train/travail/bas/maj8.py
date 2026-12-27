# sixieme tour : coulee par morceaux, normales ponderees, ceinture de bavure en plaque nette, soin des petits contours
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:100]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]
coupe("def _normales(o, f, M", "def _onde(P, k, g):", '''def _normales(o, f, M, vif=.022):
    """Normales relues sur le champ un peu a l'interieur de chaque face, puis moyennees autour de chaque sommet, par aires, entre faces qui font moins de 50 degres : arrondis lisses, grandes faces planes, aretes vives nettes."""
    me = o.data; W = np.diag([IN, IN, IN, 1.0]) @ np.array(VERS_BLENDER) @ np.array(M, float); I = np.linalg.inv(W); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) @ I[:3, :3].T + I[:3, 3]
    F = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3); C = V[F].mean(1); d = C[:, None] - V[F]; l = np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9)
    N = fd.gradient(f, fd._projette(f, (V[F] + d * np.minimum(vif / l, .34)).reshape(-1, 3), 1, .03), .003); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; G = np.cross(b - a, c - a); A = np.linalg.norm(G, axis=1); G = np.repeat(G / np.maximum(A, 1e-12)[:, None], 3, 0); A = np.repeat(A, 3)
    k = (N * G).sum(1) < .35; N[k] = G[k]; R = N.copy(); v = F.ravel(); o1 = np.lexsort((-A, v)); deb = np.r_[0, np.nonzero(np.diff(v[o1]))[0] + 1, len(v)]; seuil = math.cos(math.radians(50))
    for i, j in zip(deb[:-1], deb[1:]):
        t = o1[i:j]; Q = N[t]; reste = np.ones(len(t), bool)
        while reste.any():
            q = np.nonzero(reste)[0]; g = q[Q[q] @ Q[q[0]] > seuil]; g = g if len(g) else q[:1]; m = (Q[g] * (A[t[g]] + 1e-9)[:, None]).sum(0); R[t[g]] = m / max(np.linalg.norm(m), 1e-12); reste[g] = False
    RN = W[:3, :3] / IN; me.normals_split_custom_set((R @ RN.T).tolist()); me.update(); return o


def _reduit(V, F, n, soin=(), force=.002):
    """Reduction d'un maillage ferme a n triangles ; soin : boules [(centre, rayon)] dont les petits contours sont menages."""
    if n >= len(F): return V, F
    me = bpy.data.meshes.new("r"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("r", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = n / len(F); m.use_collapse_triangulate = True
    if len(soin):
        g = o.vertex_groups.new(name="s"); w = np.ones(len(V))
        for c, q in soin: w = np.minimum(w, np.clip((np.linalg.norm(V - np.array(c, float), axis=1) - q) / (.3 * q), 0, 1) * .5 + .5)
        g.add(np.nonzero(w >= 1)[0].tolist(), 1.0, "REPLACE")
        for i in np.nonzero(w < 1)[0]: g.add([int(i)], float(w[i]), "REPLACE")
        m.vertex_group = "s"; m.vertex_group_factor = force
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); q = o.evaluated_get(dg).to_mesh(); A = np.empty(len(q.vertices) * 3); q.vertices.foreach_get("co", A); q.calc_loop_triangles(); B = np.empty(len(q.loop_triangles) * 3, np.int32); q.loop_triangles.foreach_get("vertices", B); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return A.reshape(-1, 3), B.reshape(-1, 3).astype(np.int64)


def _triangles(p):
    """Sommets et triangles d'une Piece."""
    from mathutils.geometry import tessellate_polygon
    F = []
    for f in p.f:
        if len(f) == 3: F.append(f); continue
        n = sum((np.cross(p.v[f[i]] - p.v[f[0]], p.v[f[i + 1]] - p.v[f[0]]) for i in range(1, len(f) - 1)), np.zeros(3))
        for t in tessellate_polygon([[tuple(p.v[i]) for i in f]]):
            a, b, c = (f[i] for i in t); F.append((a, b, c) if np.cross(p.v[b] - p.v[a], p.v[c] - p.v[a]) @ n > 0 else (a, c, b))
    return p.v, np.array(F, np.int64)


def coulee(L, nom, fin="train_blanc", M=None, pas=.045, zones=(), nettes=True, plaques=(), soin=()):
    """Piece de fonderie en un ou plusieurs volumes : [(champ, lo, hi, triangles)]. Chaque volume a sa boite et son budget ; plaques : [(Piece, champ)] ajoutees telles quelles. Aretes usinees nettes."""
    m0 = fd.maille; M = K.T2H if M is None else M; f = union(*[q[0] for q in L], *[q[1] for q in plaques])

    def m1(*_):
        V, F, k = [], [], 0
        for g, lo, hi, n in L:
            v, t = m0(g, lo, hi, pas); v, t = _reduit(_aretes(g, v, t, pas) if nettes else v, t, n, soin); V.append(v); F.append(t + k); k += len(v)
        for q, _g in plaques:
            v, t = _triangles(q); V.append(v); F.append(t + k); k += len(v)
        return np.vstack(V), np.vstack(F)
    fd.maille = m1
    try:
        return _normales(coule(f, None, None, nom, 0, fin, M, pas, zones=zones, vif=.03), f, M)
    finally:
        fd.maille = m0


''')
r('return fonderie(f, (-1.98, 12.25, -1.98), (1.98, 14.45, 3.08), "BAS_COLLIER", 3450)', 'return coulee([(f, (-1.98, 12.25, -1.98), (1.98, 14.45, 3.08), 3450)], "BAS_COLLIER")')
# ---- compas : corps et plaque de bavure
r('"""Champ du forgeage commun aux deux branches, decrit pour l\'inferieure (la superieure est la meme piece retournee d\'un demi-tour autour de s) : plaque en A a bords releves des deux cotes, section en I.', '"""Forgeage commun aux deux branches, decrit pour l\'inferieure (la superieure est la meme piece retournee d\'un demi-tour autour de s) : plaque en A a bords releves des deux cotes, section en I. Rend le champ du corps et le contour de la ceinture de bavure.')
r('ext = fd._polygone(adouci(E, RE, 15))', 'ext = fd._polygone(adouci(E, RE, 7))')
r('    d = .29; pc = col - .235;', '''    C = [(1.885, .38), (1.935, 1.50), (col, D - col), (col, 4.785), (g(4.785), 4.785), (-1.885, 1.47), (-1.86, .38), (-1.26, .38)] + arche[1:-1] + [(1.26, .38)]; ceinture = adouci(C, [0, 1.3, .40, 0, 0, .7, 0, 0] + [.12] * (len(arche) - 2) + [0], 13)
    d = .29; pc = col - .235;''')
r('[.12, .30, .26, .18, .3, .3, .4, .4, .4, .3, .2, .20, .5, .12], 15))', '[.12, .30, .26, .18, .3, .3, .4, .4, .4, .3, .2, .20, .5, .12], 8))')
r('h = np.interp(s, [.7, 1.1, 1.9, 2.6, 6], [e + .075, e + .07, e + .03, e, e]); m = np.clip((a - .065) / .03, 0, 1)', 'h = np.interp(s, [.7, 1.1, 1.9, 2.6, 6], [e + .075, e + .07, e + .03, e, e])')
r('lat = (ext(G) + tan * np.maximum(a - .08, 0) + .024 * m * m * (3 - 2 * m)) / math.hypot(1, tan); dalle = fd._i2(lat, a - h, .06)     # ceinture de bavure en relief, puis depouille', 'lat = (ext(G) + .024 + tan * np.maximum(a - .07, 0)) / math.hypot(1, tan); dalle = fd._i2(lat, a - h, .06)                 # flancs en depouille, en retrait de la ceinture de bavure')
r('''cylindre((TROU[0], TROU[1], 1), .098, 0), r=.01)
    return f
''' if False else '(TROU[0], TROU[1], 1), .098, 0), r=.01)\n    return f\n', '(TROU[0], TROU[1], 1), .098, 0), r=.01)\n    return f, ceinture\n')
coupe("def champ_bas():", "# ================================================================== 6. boulons des compas", '''EP = .07                                          # demi-largeur de la ceinture de bavure [P]


def ceinture(C, haut=False):
    """Plaque de la ceinture de bavure, qui depasse des flancs de 0,024 : piece et champ."""
    S = np.diag([-1.0, 1, -1, 1]) if haut else np.eye(4); return extrusion(C, -EP, EP, [cercle(*TROU, .115, 12)], "train_blanc").T(S), prisme(C, S, -EP, EP, 0)


def champ_bas():
    f, C = forge(LB, OEIL_B, -.035, -.93, .265, trou=True, pave_=True); return f, ceinture(C)


def champ_haut():
    m, C = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, .29, .505, trou=True); f = lambda P: m(P * [-1.0, 1.0, -1.0])                 # demi-tour autour de s : grandes pastilles dessus, petites dessous
    c = enveloppe([(-.05, .05, .42), (.34, .87, .29)], 28); o = prisme(c, PYZ, 1.47, X_PIED[1], .035)                                    # oreille percee sous le pivot gauche seulement [P] [V]
    f = union(f, o, r=.12); f = moins(f, cylindre((1, .34, .89), (3, .34, .89), .105, 0), r=.012); f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), R_AXE + .012, 0)); return moins(f, cylindre((X_PIED[1] - .055, 0, 0), (3, 0, 0), .50, 0), r=.012), ceinture(C, True)


def compas(haut):
    f, q = champ_haut() if haut else champ_bas(); L, w = (LH, -1) if haut else (LB, 1); xm = sum(X_PIED) / 2; soin = [((c * xm, .07, w * .45), .36) for c in (1, -1)] + [((-w * abs(TROU[0]), TROU[1], 0), .16)]
    return coulee([(f, (-1.97, -.78, -.80), (1.97, L + .58, 1.22 if haut else .56), 3500)], "BAS_COMPAS_HAUT" if haut else "BAS_COMPAS_BAS", M=K.T2H @ (MH if haut else MB), plaques=[q], soin=soin)


''')
r('tour(champ_haut(), (-TROU[0], TROU[1])', 'tour(union(champ_haut()[0], champ_haut()[1][1]), (-TROU[0], TROU[1])'); r('tour(champ_bas(), TROU', 'tour(union(champ_bas()[0], champ_bas()[1][1]), TROU')
# ---- fourche, essieu, mastics
r('return fonderie(champ_fourche(), (-1.613, YE - R_MOYEU - .037, -1.587), (X1M + .02, Y1F + .05, 3.18), "BAS_FOURCHE", 6100, pas=.05, zones=[(fond, "soute_blanc")])', 'return coulee([(champ_fourche(), (-1.613, YE - R_MOYEU - .037, -1.587), (X1M + .02, Y1F + .05, 3.18), 6100)], "BAS_FOURCHE", pas=.05, zones=[(fond, "soute_blanc")], soin=[(((x0 + x1) / 2, (y0 + y1) / 2, 3.0), .60), ((4.47, YE + .04, ZE + .97), .48)])')
r('return fonderie(bosse(f, .010, 6.0, 1.0), (-.50, -.50, -.05), (.50, .50, .48), "BAS_BOULON_ESSIEU", 380, "mastic_noir", M=K.T2H @ M, pas=.035, nettes=False)', 'return coulee([(bosse(f, .010, 6.0, 1.0), (-.50, -.50, -.05), (.50, .50, .48), 380)], "BAS_BOULON_ESSIEU", "mastic_noir", K.T2H @ M, .035, nettes=False)')
s = s.replace('return morceaux(', 'return coulee('); r('240)], "BAS_MASTIC_COLLIER", "mastic_noir")', '240)], "BAS_MASTIC_COLLIER", "mastic_noir", pas=.03, nettes=False)'); r('return coulee(L, "BAS_MASTIC_GENOU", "mastic_noir", pas=.025)', 'return coulee(L, "BAS_MASTIC_GENOU", "mastic_noir", pas=.025, nettes=False)'); r('70)], "BAS_MASTIC_TETE", "mastic_noir")', '70)], "BAS_MASTIC_TETE", "mastic_noir", pas=.03, nettes=False)')
open(p, "w", encoding="utf-8").write(s); print("ok", s.count("fonderie("), s.count("morceaux("))
