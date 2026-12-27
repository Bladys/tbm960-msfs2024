B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/"
def change(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    import ast, os; ast.parse(s); open(B + f + ".neuf", "w", encoding="utf-8", newline="\n").write(s); os.replace(B + f + ".neuf", B + f); print(f, "ok")
change("atelier.py", [('"TBM960_ECRAN_TAC_G", "TBM960_ECRAN_TAC_D");', '"TBM960_ECRAN_TAC_G", "TBM960_ECRAN_TAC_D", "TBM960_ECRAN_SEC");')])
change("jeu.py", [('''# ------------------------------------------------------------------ matieres
def matiere(nom):''', '''def ancre(X, mini=20.0, fond_=22.0):
    """Le jeu efface les tres petits objets separes, meme au niveau 0. Un triangle de 0,2 mm, cache 22 mm derriere la tole, agrandit la sphere des voyants plus petits que 20 mm sans rien changer a l'image. Rend le nombre de noeuds touches."""
    k = 0
    for n, a in X.items():
        if set(a.prims) != {"CKP_VOYANTS"} or a.taille() >= mini: continue
        p, gros = a.parent, False
        while p in X: gros = gros or X[p].taille() > 150; p = X[p].parent
        if gros: continue                                  # voyant porte par une grande piece mobile (volant, manette) : le triangle ressortirait derriere elle
        V, N, U, T = fond(a.prims["CKP_VOYANTS"]); F = V[T]; g = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); s = np.linalg.norm(g, axis=1); w = g.sum(0) / max(np.linalg.norm(g.sum(0)), 1e-12); c = (F.mean(1) * s[:, None]).sum(0) / s.sum() - w * fond_ * .001; u = np.cross(w, [0, 1.0, 0]); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .1 else np.array([1.0, 0, 0]); v = np.cross(w, u); e = .0002
        a.prims["CKP_VOYANTS"].append((np.array([c, c + u * e, c + v * e]), np.tile(w, (3, 1)), np.repeat(U[:1], 3, 0), np.array([[0, 1, 2]]))); k += 1
    return k


# ------------------------------------------------------------------ matieres
def matiere(nom):'''),
('''    X = vibration(X, P); table''', '''    print("  %d petits voyants agrandis par un triangle cache" % ancre(X)); X = vibration(X, P); table''')])
def aj(f,t): open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"+f,"a",encoding="utf-8").write(t)
aj("socle/A_LIRE.md", '''
**Réponse du socle à `planche_centre` (et pour `comportements`), 21 h 27.**
1. Les voyants restent des nœuds séparés, avec leurs noms. Pour que le jeu ne les efface pas, l'export ajoute à chaque voyant de moins de 20 mm un triangle de 0,2 mm caché 22 mm derrière la tôle : sa sphère grandit, l'image ne change pas (`jeu.ancre`). Reste à voir dans le jeu ; si un voyant manque encore, on le fondra dans son bouton.
2. `TBM960_ECRAN_SEC` est déjà ajouté à `ECRANS`, pour le MD302 si `g3000` en fait une page.
— `socle`
''')
