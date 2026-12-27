t = open("blocs/60_champs.py", encoding="utf8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
r("def coule_(f, lo, hi, nom, tri, fin, cachee, L, pas=.075, part=.09):", '''def repare(me):
    """ferme et nettoie un maillage reduit (pouces) : triangles nuls, faces doubles, petits trous"""
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(6):
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-3); bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.index_update(); vu, tue = {}, set()
        for f in bm.faces:
            c = frozenset(v.index for v in f.verts)
            if c in vu: tue |= {vu.pop(c), f}
            else: vu[c] = f
        for e in bm.edges:
            if len(e.link_faces) > 2: tue.add(min(e.link_faces, key=lambda f: f.calc_area()))
        if tue: bmesh.ops.delete(bm, geom=list(tue), context="FACES")
        b = [e for e in bm.edges if len(e.link_faces) == 1]
        if b: bmesh.ops.holes_fill(bm, edges=b, sides=8)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        if not tue and not b and all(f.calc_area() > 2e-6 for f in bm.faces): break
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()


def cale(f, V, F_, L, t):
    """derniere mise au point : sommets poses sur la surface, puis sur les aretes ; annulee la ou un triangle s'ecraserait ou se retournerait"""
    def nor(V): a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; n = np.cross(b - a, c - a); s = np.linalg.norm(n, axis=1); return n / np.maximum(s, 1e-12)[:, None], s / 2
    n0, _ = nor(V); V1 = C._projette(f, V, 2, .02); V2, m = accroche(V1, L, t)
    for W_ in (V1, V):
        for _ in range(12):
            n, s = nor(V2); bad = (s < 5e-5) | ((n * n0).sum(1) < .35)
            if not bad.any(): return V2, m
            i = np.unique(F_[bad]); V2[i] = W_[i]; m[i] = False
    return V2, m


def coule_(f, lo, hi, nom, tri, fin, cachee, L, pas=.075, part=.09):''')
r("bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); V, F_ = lit(); V2, m2 = accroche(C._projette(f, V, 2, .02), L, .05); k = cachee(V2); V = V2", "repare(me); V, F_ = lit(); V, m2 = cale(f, V, F_, L, .05); k = cachee(V)")
r('fa = float(os.environ.get("PP_F", 0)); V1 = lit()[0]; passe(np.where(accroche(V1, L, .01)[1], .9, 1.0) if fa else None, tri, fa); me = o.data', "passe(None, tri); me = o.data")
r("    def passe(libre, but, fa=1.0):\n", "    def passe(libre, but):\n"); r('g = o.vertex_groups.new(name="w"); [g.add(np.nonzero(libre == p)[0].tolist(), float(p), "REPLACE") for p in np.unique(libre) if p > 0]; d.vertex_group = "w"; d.vertex_group_factor = fa', 'o.vertex_groups.new(name="w").add(np.nonzero(libre)[0].tolist(), 1.0, "REPLACE"); d.vertex_group = "w"; d.vertex_group_factor = 1.0'); r("passe(k.astype(float), n0", "passe(k, n0")
compile(t, "60", "exec"); open("blocs/60_champs.py", "w", encoding="utf8", newline="\n").write(t); print("ok")
