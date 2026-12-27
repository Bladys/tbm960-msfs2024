p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
# 1. plan de joint des matrices : filet gris au bout de l'oeil superieur, sans usinage du corps
r("    for a, b, q in ((-3.0, oeil[0] - .085, .49)", '''    if haut:                                                                                                                           # trace du plan de joint des matrices au bout de l'oeil, un filet ou la salete s'accroche [P]
        q = math.sqrt(R_OEIL * R_OEIL - wc * wc) + .0045; c = [(L + .49, wc - .010), (L + q, wc - .007), (L + q, wc + .007), (L + .49, wc + .010)]; a, b = oeil[0] + .012, oeil[1] - .018; plaques.append((extrusion(c, a, b, fin="plaque_grise").T(PYZ), prisme(c, PYZ, a, b, 0)))
    for a, b, q in ((-3.0, oeil[0] - .085, .49)''')
i = s.index("def usinages_genou(haut):"); j = s.index("def compas(haut):")
s = s[:i] + '''def usinages_genou():
    """Outils poses apres la reduction au bout du compas inferieur : bout de fourche dresse a plat, nervure abaissee en pente douce devant la tete du boulon, deux coins ouverts, etroits et profonds, entre l'oeil et la fourche, que le mastic comble [P]. Rend [(Piece, champ)]."""
    a = OEIL_B[0]; w0, h, sb, xb, sc, g, x0 = .35, .45, LB - .715, a - .069, LB + .30, -1.5, a - .186; n = norme((sc - sb, xb - x0, 0)); ub, ud = math.radians(35), math.radians(42)      # fond plat, pentes du bas et du cote de l'oeil
    k = n[0] * xb + n[1] * sb + h / math.tan(ud); s1 = sb - h / math.tan(ub); bas, haut = [(g, sb), (xb, sb), (x0, sc), (g, sc)], [(g, s1), ((k - n[1] * s1) / n[0], s1), ((k - n[1] * sc) / n[0], sc), (g, sc)]
    F = [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]; T = [(Piece().ajoute(np.array([(x, y, w0) for x, y in bas] + [(x, y, w0 + h) for x, y in haut]), F, [[(0.0, 0.0)] * 4] * 6, "train_blanc"),
        inter(plan((0, 0, w0), (0, 0, -1)), plan((0, sb, w0), (0, -math.sin(ub), -math.cos(ub))), plan((xb, sb, w0), (n[0] * math.sin(ud), n[1] * math.sin(ud), -math.cos(ud))), r=.05))]
    L = [([(-1.3, LB - .36), (a - .006, LB - .36), (a - .006, LB + .3), (-1.3, LB + .3)], .30, .95)] + [([(x, LB - .50), (e, LB - .50), (e, LB + .7), (x + 1.2 * k, LB + .7)], .12, .95) for x, e, k in COINS]
    return T + [(extrusion(c, u, v, fin="train_blanc"), prisme(c, np.eye(4), u, v, 0)) for c, u, v in L]


''' + s[j:]
r("outils=usinages_genou(haut),", "outils=[] if haut else usinages_genou(), epure=False,")
r("3240 if haut else 3340)]", "3240 if haut else 3280)]")
# 2. nettoyage apres usinage : seulement autour des coupes, pour ne pas toucher aux surfaces souples
r("def _taille(V, F, outils):", "def _taille(V, F, outils, epure=True):")
r('''    """Retire d'un maillage ferme les outils d'usinage, Pieces fermees : cercles et chanfreins exacts, poses apres la reduction."""''', '''    """Retire d'un maillage ferme les outils d'usinage, Pieces fermees : cercles et chanfreins exacts, poses apres la reduction. epure : refond aussi les facettes presque planes loin des coupes."""''')
r("bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2.5), verts=bm.verts, edges=bm.edges);", "k = _neufs(bm, V, epure); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2.5), verts=list(k), edges=[e for e in bm.edges if e.verts[0] in k or e.verts[1] in k]);")
r("def _taille(V, F, outils, epure=True):", '''def _neufs(bm, V, tous):
    """Sommets d'un bmesh absents de la liste V : ceux que les coupes ont crees (ou tous)."""
    if tous: return set(bm.verts)
    from mathutils.kdtree import KDTree
    a = KDTree(len(V))
    for i, v in enumerate(V): a.insert(v, i)
    a.balance(); return {v for v in bm.verts if a.find(v.co)[2] > 1e-4}


def _taille(V, F, outils, epure=True):''')
r("outils=(), angle=50, plat=True):", "outils=(), angle=50, plat=True, epure=True):")
r("_taille(v, t, [q for q, _g in outils]) if outils", "_taille(v, t, [q for q, _g in outils], epure) if outils")
# 3. mastic des coins, sommets donnes un a un
i = s.index("def coins_genou():"); j = s.index("_A = [((0, 0), (.022, 0)")
s = s[:i] + '''def coins_genou():
    """Mastic qui comble les deux coins ouverts du compas inferieur, de part et d'autre de l'oeil : il couvre l'arrondi de la plaque et rejoint le cordon [P]. Contours (s - LB, x, w) du cote de la fourche et du cote de l'oeil, tournant du bout de la pointe vers le cordon puis au fond."""
    T = []; dos = [(-.345, .360), (-.425, .270), (-.500, .130), (-.525, .130)]; dos_ = [(-.345, .405), (-.425, .320), (-.500, .150), (-.525, .150)]
    for (x, e, k), sens, A, B in ((COINS[0], -1, [(-.525, .405), (-.470, .418), (-.330, .425), (-.215, .445)], [(-.525, None, .405), (-.470, -.616, .508), (-.335, -.590, .518), (-.215, -.600, .495)]),
                                  (COINS[1], 1, [(-.525, .405), (-.470, .420), (-.330, .425), (-.215, .445)], [(-.525, None, .405), (-.470, -.136, .440), (-.330, -.142, .455), (-.215, -.146, .488)])):      # sens : cote de la fourche
        f = [(x + k * (s + .50) + sens * .004, LB + s, w) for s, w in A + dos]; f = [(min(q[0], -.060), q[1], q[2]) if sens > 0 else (max(q[0], -.690), q[1], q[2]) for q in f]; o = [(e - sens * .003 if u is None else u, LB + s, w) for s, u, w in B + [(s, None, w) for s, w in dos_]]; n = len(f)
        F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]; F = F if sens < 0 else [t[::-1] for t in F]; T.append(Piece().ajoute(np.array(f + o), F, [[(0.0, 0.0)] * len(t) for t in F], "mastic_noir"))
    return (T[0] + T[1]).T(MB)


''' + s[j:]
# 4. cone de mastic : base nette, bague du bout de l'ecrou visible tout autour
r("(.825, 0), (.825, .374), (.89, .372), (.962, .345)", "(.868, 0), (.868, .372), (.90, .372), (.962, .345)")
r("return coulee([(bosse(bosse(cone, .016, 6.5, 3.1), .007, 13.0, 2.2), (.78, y - d, z - d)", "bossele = lambda P: cone(P) - (.016 * _onde(P, 6.5, 3.1) + .007 * _onde(P, 13.0, 2.2)) * np.clip((P[:, 0] - .885) / .10, 0, 1)      # la base reste ronde et nette\\n    return coulee([(bossele, (.78, y - d, z - d)".replace("\\\\n", "\\n"))
s = s.replace("la base reste ronde et nette\\n    return coulee", "la base reste ronde et nette\n    return coulee")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
