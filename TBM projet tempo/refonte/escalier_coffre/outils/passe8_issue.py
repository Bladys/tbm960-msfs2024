# passe 8 de l'issue (une seule fois) : dos de la garniture la ou elle deborde du panneau
f = "refonte/escalier_coffre/essai_vitrage.py"; s = open(f, encoding="utf-8").read()
v = 'bord=(4.0, 5.0)); o = issue_une_face(o)\n'; assert s.count(v) == 1
s = s.replace(v, 'bord=(4.0, 5.0)); o = issue_dos_bord(issue_une_face(o), leger(KI, C, .012, 4.4))\n')
bloc = '''def issue_dos_bord(o, C):
    """dos de la garniture, seulement la ou elle deborde du panneau : on le voit du dehors quand l'issue bascule ou est deposee ; ailleurs il touche le panneau."""
    C = T.serre(T.propre(T.direct(C)), 4.0, 5.0); c = T.direct(leger(KI, F.contour("issue")[1], .04, 6.0)); E = []; k = .5
    for i0, n in ((0, len(C)), (len(C), len(c))): E += [(i0 + i, i0 + (i + 1) % n) for i in range(n)]
    r = delaunay_2d_cdt([Vector((float(x), float(y * k))) for x, y in np.r_[C, c]], E, [], 0, 1e-7, True); P = np.array([(q[0], q[1] / k) for q in r[0]]); t = np.array([tuple(q) for q in r[2]], int); g = P[t].mean(1); e = P[t]; aire = np.abs((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 2, 0] - e[:, 0, 0]) * (e[:, 1, 1] - e[:, 0, 1])); t = t[T.dedans(g, C) & ~T.dedans(g, c) & (aire > .004)]
    a = P[t]; m = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]) < 0; t[m] = t[m][:, ::-1]
    X, N = KI.point(P, -2.6805), KI.normale(P); q = np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]); t[(q * N[t[:, 0]]).sum(1) < 0] = t[(q * N[t[:, 0]]).sum(1) < 0][:, ::-1]
    me = o.data; h = lambda w: np.array([x[:] for x in w])[:, [0, 2, 1]] * [1, 1, -1]; nom = o.name; g = (h([v.co for v in me.vertices]) / IN, [tuple(p.vertices) for p in me.polygons], h([n.vector for n in me.corner_normals]), np.array([u.uv[:] for u in me.uv_layers[0].data]), [me.materials[p.material_index].name for p in me.polygons]); jette(o)
    o = reunit(nom, [g, (X, t.tolist(), N[t].reshape(-1, 3), P[t].reshape(-1, 2) + [3000, 0], [CREME] * len(t))]); o["ouvert"] = 1; return o


'''
i = s.index("def issue_garniture(yt):"); s = s[:i] + bloc + s[i:]; open(f, "w", encoding="utf-8", newline="\n").write(s); print("pose")
