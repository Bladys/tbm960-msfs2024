B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/"
def chg(f, paires):
    s = open(B + f, encoding="utf-8").read()
    for a, b in paires:
        assert s.count(a) == 1, (f, s.count(a), a[:80]); s = s.replace(a, b)
    open(B + f, "w", encoding="utf-8", newline="\n").write(s)
chg("pieces.py", [
    ("P = ([(R + jupe, 0), (R + jupe, 1.0), (R, 1.5)] if jupe else [(R, 0)]) + [(R * .97, h - .7)", "P = ([(R + jupe, .15), (R + jupe, 1.0), (R, 1.5)] if jupe else [(R, .15)]) + [(R * .97, h - .7)"),
    ("ext = tour([(R, 0), (R * .97, h1 - .6)", "ext = tour([(R, .15), (R * .97, h1 - .6)"),
    ('{"MOBILE": tour([(R, 0), (R * .96, h - .8)', '{"MOBILE": tour([(R, .15), (R * .96, h - .8)'),
    ("(jeu, z), (jeu, z - 1.7)], n, \"noir_satin\", dessus=False); mob = tour([(r, -.55), (r, saillie - .24)", "(jeu, z), (jeu, .02)], n, \"noir_satin\", dessus=False); mob = tour([(r, .02), (r, saillie - .24)"),
    ('    hf = tour([(R, -.3), (R, z - .22)] + arrondi(R, z - .22, R - .22, z, 5)[1:] + [(R - .10, z), (a + .02, z)], 96, "noir_satin", dessus=False)      # bord exterieur\n', ""),
])
chg("controle.py", [
    ('''    """Pour chaque noeud mobile, dans toutes ses positions et entre elles : triangles qui se croisent avec le reste (les contacts deja presents au repos sont donnes a part)."""
    O =''', '''    """Pour chaque noeud mobile, dans toutes ses positions et entre elles : triangles qui se croisent avec le reste. au_repos : contacts deja presents en position 0.
    dans_leur_trou : poussoir, touche ou bouton dont l'axe est perpendiculaire a la tole qu'il traverse (il s'enfonce dans son propre trou : normal, rien ne se voit)."""
    O ='''),
    ("X, repos = {}, {}\n", "X, repos, trou = {}, {}, {}\n"),
    ('''            t, v, _ = _arbre(O[n], deplacement(m, x)); lo, hi = v.min(0), v.max(0)
            for k, (u, w, _) in T.items():''', '''            t, v, _ = _arbre(O[n], deplacement(m, x)); lo, hi = v.min(0), v.max(0); ax = R.dir_blender(np.array(m["axe"], float)); ax = ax / np.linalg.norm(ax)
            for k, (u, w, tw) in T.items():'''),
    ('''                if p: (repos if x == 0 else X)''', '''                if not p: continue
                q = tw[sorted({j for _, j in p})]; N = np.cross(w[q[:, 1]] - w[q[:, 0]], w[q[:, 2]] - w[q[:, 0]]); N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-15)[:, None]
                if np.abs(N @ ax).min() > .97: trou.setdefault(n + " / " + k, {})["%g" % round(x, 2)] = len(p)
                else: (repos if x == 0 else X)'''),
    ("au_repos=repos)", "au_repos=repos, dans_leur_trou=trou)"),
])
print("ok")
