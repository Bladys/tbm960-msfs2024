# passe 9 (une seule fois) : envers visibles trouves par la tournee (sangles, joint et liseré de la porte du coffre, contremarche, bord de l'issue, volet exterieur)
D = "refonte/escalier_coffre/"
def change(f, paires):
    s = open(D + f, encoding="utf-8").read()
    for a, b in paires: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf-8", newline="\n").write(s); print(f, len(paires), "changements")

change("essai_coffre.py", [
 ("JOINT = [(-.012, -.052), (-.47, -.084)] + ", "JOINT = [(-.13, -.0515), (-.012, -.052)] + "),
 ("(-.935, -1.035), (-.935, -.985), (-.85, -.93), (-.85, -.71)]", "(-.975, -1.032), (-.975, -.985), (-.85, -.93), (-.85, -.71)]"),
 ('''r = RB.ruban(np.c_[q, np.full(len(q), a)], np.c_[n, np.zeros(len(q))], "sangle_sombre", section=lg); z = r.v.reshape(-1, 4, 3); z[..., 2] = a + np.sign(z[..., 2] - a) * np.array([.5, .488, .488, .5]); s += r      # largeur vraie partout : RB.ruban elargit les coudes''',
  '''m = len(q)
        for i0, i1, t in ((9, m - 9, 0), (0, 10, 1), (m - 10, m, 1)):      # brin du dessous : sa face du dessus ; boucles et brins cousus : leur face du dehors, qui est l'autre cote de la meme sangle
            k = slice(i0, i1); r = RB.ruban(np.c_[q[k] + .05 * t * n[k], np.full(i1 - i0, a)], np.c_[n[k] * (1 - 2 * t), np.zeros(i1 - i0)], "sangle_sombre", section=lg); z = r.v.reshape(-1, 4, 3); z[..., 2] = a + np.sign(z[..., 2] - a) * np.array([.5, .488, .488, .5]); s += r      # largeur vraie partout : RB.ruban elargit les coudes'''),
])
change("essai_escalier.py", [("bord = revolution([(-.066, 1.375), (-.20, 1.36),", "bord = revolution([(-.066, 1.41), (-.20, 1.36),")])
s = open(D + "essai_vitrage.py", encoding="utf-8").read(); i = s.index("def issue_dos_bord(o, C):"); j = s.index("def issue_garniture(yt):")
s = s[:i] + '''def issue_dos_bord(o, C, lo):
    """dos de la garniture, seulement la ou elle deborde du panneau : on le voit du dehors quand l'issue bascule ou est deposee ; ailleurs il touche le panneau. Il part du bord du chant et passe sous le cadre."""
    from mathutils import Vector; from mathutils.geometry import delaunay_2d_cdt
    C = T.serre(T.propre(T.direct(C)), 4.0, 5.0); q = T.serre(F.contour("issue")[1], .2, .2); cote = lambda u, s: (s * q[np.abs(q[:, 0] - u) < .15][:, 1] * 1.0).max() * s - .05 * s; ut = q[:, 0].min() + .05; A = {1: q[:, 1].max(), -1: q[:, 1].min()}; rive = []
    for s in (1, -1): coin = q[np.argmax(-q[:, 0] + s * q[:, 1])] + [.04, -.04 * s]; b = [(u, cote(u, s)) for u in np.linspace(-.3, -21.3, 6)] + [tuple(coin), (ut, A[s] - 3.0 * s)]; rive += b if s > 0 else b[::-1]
    c = T.direct(np.array(rive)); lo = T.decale(T.direct(lo), .03); E = []; k = .5; i0 = 0; L = (C, c, lo)
    for b in L: E += [(i0 + i, i0 + (i + 1) % len(b)) for i in range(len(b))]; i0 += len(b)
    r = delaunay_2d_cdt([Vector((float(x), float(y * k))) for x, y in np.concatenate(L)], E, [], 0, 1e-7, True); P = np.array([(z[0], z[1] / k) for z in r[0]]); t = np.array([tuple(z) for z in r[2]], int); vec = lambda t: (P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); aire = lambda t: (lambda e, f: e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0])(*vec(t)); g = P[t].mean(1)
    t = t[T.dedans(g, C) & ~T.dedans(g, c) & ~T.dedans(g, lo) & (np.abs(aire(t)) > .004)]; h = np.where(T.distance(P, C) < .002, -2.6805, np.where(T.distance(P, lo) < .002, -2.655, -2.56)); X, N = KI.point(P, h), KI.normale(P); m = (np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]) * N[t[:, 0]]).sum(1) < 0; t[m] = t[m][:, ::-1]
    me = o.data; e = lambda w: np.array([x[:] for x in w])[:, [0, 2, 1]] * [1, 1, -1]; nom = o.name; G = (e([v.co for v in me.vertices]) / IN, [tuple(p.vertices) for p in me.polygons], e([n.vector for n in me.corner_normals]), np.array([u.uv[:] for u in me.uv_layers[0].data]), [me.materials[p.material_index].name for p in me.polygons]); jette(o)
    o = reunit(nom, [G, (X, t.tolist(), N[t].reshape(-1, 3), P[t].reshape(-1, 2) + [3000, 0], [CREME] * len(t))]); o["ouvert"] = 1; print("dos de bordure :", len(t), "triangles"); return o


''' + s[j:]
for a, b in (("o = issue_dos_bord(issue_une_face(o), leger(KI, C, .012, 4.4))", "o = issue_dos_bord(issue_une_face(o), leger(KI, C, .012, 4.4), leger(KI, lo, .06, 6.0))"),
             ('def tole_dos_leger(nom, k, C, trous=(), d0=-.05, fin_dos="primaire_vert", **m):', 'def tole_dos_leger(nom, k, C, trous=(), d0=-.05, fin_dos="primaire_vert", plan=.06, **m):'),
             ("l = lambda c: leger(k, c, .06, 8.0, plan=.06); P, Tr, _, _ = T.triangule(l(C)", "l = lambda c: leger(k, c, .06, 8.0, plan=plan); P, Tr, _, _ = T.triangule(l(C)"),
             ('return tole_dos_leger("ISSUE_POIGNEE_EXT", KI, T.propre(C), d0=-.055, d1=0.0,', 'return tole_dos_leger("ISSUE_POIGNEE_EXT", KI, T.propre(C), d0=-.055, d1=0.0, plan=.012,')):
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
open(D + "essai_vitrage.py", "w", encoding="utf-8", newline="\n").write(s); print("vitrage")
