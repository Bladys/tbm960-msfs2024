p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
r("import bpy\nimport numpy as np\n", "import bmesh\nimport bpy\nimport numpy as np\n")
# normales : la face la plus large commande, les petits pans prennent le degrade
r('def _normales(o, f, M, vif=.022):\n    """Normales relues sur le champ un peu a l\'interieur de chaque face, puis moyennees autour de chaque sommet, par aires, entre faces qui font moins de 50 degres : arrondis lisses, grandes faces planes, aretes vives nettes."""',
  'def _normales(o, f, M, vif=.022, angle=50):\n    """Normales relues sur le champ un peu a l\'interieur de chaque face, puis moyennees autour de chaque sommet entre faces qui font moins de angle degres ; les faces larges commandent, les petits pans prennent le degrade : grandes faces planes, aretes vives nettes."""')
r("A = np.linalg.norm(G, axis=1); G = np.repeat(G / np.maximum(A, 1e-12)[:, None], 3, 0); A = np.repeat(A, 3)", "A = np.linalg.norm(G, axis=1); G = np.repeat(G / np.maximum(A, 1e-12)[:, None], 3, 0); h = A / np.maximum(np.linalg.norm(np.stack([b - a, c - b, a - c]), axis=2).max(0), 1e-9); A = np.repeat(A * (h * h + 1e-6), 3)")
r("seuil = math.cos(math.radians(50))", "seuil = math.cos(math.radians(angle))")
r("m = (Q[g] * (A[t[g]] + 1e-9)[:, None]).sum(0)", "m = (Q[g] * (A[t[g]] + 1e-15)[:, None]).sum(0)")
r("force=.006, biais=None, outils=()):", "force=.006, biais=None, outils=(), angle=50):")
r("return _normales(coule(f, None, None, nom, 0, fin, M, pas, zones=zones, vif=.03), f, M)", "return _normales(coule(f, None, None, nom, 0, fin, M, pas, zones=zones, vif=.03), f, M, angle=angle)")
# nettoyage apres usinage
r('booleen(T[0], T[1:]); jette(*T[1:]); me = T[0].data; me.calc_loop_triangles();',
  'booleen(T[0], T[1:]); jette(*T[1:]); me = T[0].data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.002); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.calc_loop_triangles();')
r("""foret([(Y0F - .3, 0), (Y0F - .3, 1.365), (Y0F + .02, 1.045), (Y0F + .22, 1.045), (Y0F + .22, 0)], AXEY, 44),                 # dessous ouvert""",
  """foret([(Y0F - .3, 0), (Y0F - .3, 1.05), (Y0F + .10, 1.05), (Y0F + .10, 0)], AXEY, 32),                                       # dessous ouvert, bord noye sous l'anneau noir""")
r("""foret([(8.5, 0), (8.5, RT + .03), (Y1F - .07, RT + .03), (Y1F - .07, 1.335), (Y1F - .035, 1.335), (Y1F + .30, 1.67), (Y1F + .30, 0)], AXEY, 44),      # lamage ou se loge le joint racleur en butee, alesage du tube""",
  """foret([(Y1F - .07, 0), (Y1F - .07, 1.335), (Y1F - .035, 1.335), (Y1F + .30, 1.67), (Y1F + .30, 0)], AXEY, 44),                 # lamage ou se loge le joint racleur en butee""")
r('zones=[(fond, "soute_blanc")], soin=[((.06, 8.92, -1.45), .50)])', 'zones=[(fond, "soute_blanc")], soin=[((.06, 8.92, -1.45), .50)], angle=72)')
# nez : raccord vif sous le croissant, petit conge sur les flancs
r("    f = union(union(tete, bec, r=.03), prisme(nez, PYZ, -1.10, 1.10, .04), r=.04)\n",
  "    t2, nz = union(tete, bec, r=.03), prisme(nez, PYZ, -1.10, 1.10, .04)\n\n    def f(Q):                                                                                                                          # le nez : petit conge sur ses flancs, raccord vif sous le croissant [P]\n        a, b = t2(Q), nz(Q); q = .045 * np.clip((Q[:, 1] - 8.30) / .12, 0, 1); return np.maximum(q, np.minimum(a, b)) - np.hypot(np.maximum(q - a, 0), np.maximum(q - b, 0))\n")
# anneau noir : levre etalee sur le bord de l'ouverture
r("(Y0F + .05, .555), (Y0F + .20, .545), (Y0F + .20, 1.03), (Y0F + .03, 1.03), (Y0F - .008, .95)], AXEY, .0), .016, 7.0, 1.2), .008, 15.0, .5)",
  "(Y0F + .05, .555), (Y0F + .09, .545), (Y0F + .09, 1.04), (Y0F + .02, 1.04), (Y0F + .012, 1.075), (Y0F - .008, 1.055), (Y0F - .016, .95)], AXEY, .0), .012, 7.0, 1.2), .007, 15.0, .5)")
r("(1.1, Y0F + .25, 1.1), 400)", "(1.1, Y0F + .15, 1.1), 420)")
r("plan((0, 8.722, 0), (0, -1.0, .0)), r=.05)", "plan((0, 8.722, 0), (0, -1.0, .0)), plan((0, 0, 2.89), (0, 0, -1.0)), r=.05)"); r("cylindre((.012, 9.0, 2.87), (.012, 9.0, 3.05), .24, .02)", "cylindre((.012, 9.0, 2.885), (.012, 9.0, 3.05), .24, .0)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
