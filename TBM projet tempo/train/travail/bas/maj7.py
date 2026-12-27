# cinquieme tour : normales lisses sur les arrondis, nettes sur les aretes ; pastilles ; colliers ; budget
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:100]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
r('def _reduit(V, F, n):', '''def _normales(o, f, M, vif=.022):
    """Normales relues sur le champ : au sommet meme la ou la surface est lisse (arrondis, conges), un peu a l'interieur de chaque face au bord d'une vraie arete."""
    me = o.data; W = np.diag([IN, IN, IN, 1.0]) @ np.array(VERS_BLENDER) @ np.array(M, float); I = np.linalg.inv(W); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) @ I[:3, :3].T + I[:3, 3]
    F = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3); N0 = fd.gradient(f, V, .003)[F].reshape(-1, 3); C = V[F].mean(1); d = C[:, None] - V[F]; l = np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9)

    def dedans(e): return fd.gradient(f, fd._projette(f, (V[F] + d * np.minimum(e / l, .34)).reshape(-1, 3), 1, .03), .003)
    Na, N1 = dedans(.006), dedans(vif); lisse = ((N0 * Na).sum(1) > math.cos(math.radians(12))) & ((N0 * N1).sum(1) > math.cos(math.radians(33))); N = np.where(lisse[:, None], N0, N1)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; G = np.cross(b - a, c - a); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12); G = np.repeat(G, 3, 0); k = (N * G).sum(1) < .35; N[k] = G[k]; RN = W[:3, :3] / IN; me.normals_split_custom_set((N @ RN.T).tolist()); me.update(); return o


def _reduit(V, F, n):''')
r('return coule(union(*[q[0] for q in L]), None, None, nom, 0, fin, K.T2H if M is None else M, pas, vif=vif)', 'M = K.T2H if M is None else M; f = union(*[q[0] for q in L]); return _normales(coule(f, None, None, nom, 0, fin, M, pas, vif=vif), f, M)')
r('return coule(f, lo, hi, nom, triangles, fin, K.T2H if M is None else M, pas, zones=zones, vif=vif)', 'M = K.T2H if M is None else M; return _normales(coule(f, lo, hi, nom, triangles, fin, M, pas, zones=zones, vif=vif), f, M)')
r(', vif=.014)', ')', 0); r(', vif=.016)', ')', 0)
# pastilles posees sur le bossage
r('(c * x1, 0, 0), av + .03, .045)', '(c * x1, 0, 0), av - .012, .045)'); r('f = union(f, cylindre((c * xm, .07, .05), (c * xm, .07, av), .322, .012), r=.035)', 'f = union(f, cylindre((c * xm, .07, .05), (c * xm, .07, av), .305, .014), r=.025)')
# mastic du genou plus doux
r('(.795, .415), (.87, .415), (1.0, .39), (1.13, .34), (1.25, .265), (1.335, .175), (1.385, .085), (1.40, 0)]', '(.795, .415), (.87, .415), (1.0, .39), (1.13, .335), (1.25, .26), (1.34, .17), (1.395, .085), (1.41, 0)]'); r('bosse(bosse(cone, .018, 6.0, 1.9), .008, 15.0, .6), (.72, y - d, z - d), (1.47, y + d, z + d), 460)', 'bosse(bosse(cone, .017, 5.5, 1.9), .005, 14.0, .6), (.72, y - d, z - d), (1.47, y + d, z + d), 520)')
r('y - d, z - d), (b + .06, y + d, z + d), 190))', 'y - d, z - d), (b + .06, y + d, z + d), 170))')
# colliers
r('[(-.95, 3.08, -.385, .05), (-1.25, 3.0, -.35, .07)]);', '[(-.95, 3.08, -.385, .05), (-1.25, 3.0, -.35, .07)], larg=.23);')
r('bout = balaye(souple([b(3.02, .075, .02), b(3.3, .07, .04), b(3.6, .06, .05), b(3.92, .055, .05)], .3), 1.0, 6, "teflon", aplat=(.115, .024, (0, 0, 1.0)))', 'bout = balaye(souple([b(3.0, .05, .06), b(3.3, .045, .09), b(3.6, .03, .10), b(3.93, .02, .10)], .3), 1.0, 8, "teflon", aplat=(.12, .034, (.287, 0, .958)))')
# budget
r('"BAS_FOURCHE", 6600', '"BAS_FOURCHE", 6100'); r('"BAS_COLLIER", 3700', '"BAS_COLLIER", 3450'); r('"BAS_COMPAS_HAUT", 4000', '"BAS_COMPAS_HAUT", 3850'); r('"BAS_COMPAS_BAS", 4000', '"BAS_COMPAS_BAS", 3850')
r('], YE, ZE, 28, "alu_brut", ferme=True).T(K.T2H), "BAS_ECROU_ESSIEU")', '], YE, ZE, 26, "alu_brut", ferme=True).T(K.T2H), "BAS_ECROU_ESSIEU")')
r('for u, q in P][::c], y, z, 20, "mastic_noir"', 'for u, q in P][::c], y, z, 18, "mastic_noir"')
open(p, "w", encoding="utf-8").write(s); print("ok")
