f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# dos des encadrements : plus leger, a l'ecart des faces vues
change('r = leger(k, c, .08, 6.0, plan=.08); lr = largeur_conge(nom, T._dehors(r)) - .02', 'r = leger(k, c, .16, 9.0, plan=.16); lr = largeur_conge(nom, T._dehors(r)) - .02')
change('(r, [(-.10, -.34), (.30, -2.06), (lr, fond + .03)], [CREME] * 2, -1)', '(r, [(.10, -.36), (.40, -2.06), (lr, fond + .15)], [CREME] * 2, -1)')
# peau et volet de l'issue : dos en nappe legere
change('''def issue_peau():
    c = _ci(.005, 3.6); n =''', '''def tole_dos_leger(nom, k, C, trous=(), d0=-.05, fin_dos="primaire_vert", **m):
    """T.tole dont le dos, cache dans le panneau, est une nappe a peu de points"""
    o = T.tole(nom, k, C, trous=trous, d0=d0, dos=False, **m); me = o.data; e = lambda q: np.array([x[:] for x in q])[:, [0, 2, 1]] * [1, 1, -1]; f = [me.materials[p.material_index].name for p in me.polygons]
    g = (e([v.co for v in me.vertices]) / IN, [tuple(p.vertices) for p in me.polygons], e([n.vector for n in me.corner_normals]), np.array([u.uv[:] for u in me.uv_layers[0].data]), f); jette(o); l = lambda c: leger(k, c, .06, 8.0, plan=.06); P, Tr, _, _ = T.triangule(l(C), [l(c) for c in trous], (9.0, 14.0)); N = k.normale(P); r = Tr[:, ::-1]
    return reunit(nom, [g, (k.point(P) + d0 * N, r.tolist(), -N[r].reshape(-1, 3), (P[r] * [-1, 1]).reshape(-1, 2) + [2000, 0], [fin_dos] * len(r))])


def issue_peau():
    c = leger(KI, F.contour("issue")[1], .02, 3.6, plan=.005); n =''')
change('return T.tole("ISSUE_PEAU", KI, T.decale(c, -J),', 'return tole_dos_leger("ISSUE_PEAU", KI, T.decale(c, -J),')
change('return T.tole("ISSUE_POIGNEE_EXT", KI, T.propre(C), d0=-.055, d1=0.0, maille=(2.2, 3.4), biseau=.012, fin="fuselage_ext", fin_dos="primaire_vert", bord=(3.0, 3.2))', 'return tole_dos_leger("ISSUE_POIGNEE_EXT", KI, T.propre(C), d0=-.055, d1=0.0, maille=(2.2, 3.4), biseau=.012, fin="fuselage_ext", bord=(3.0, 3.2))')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
