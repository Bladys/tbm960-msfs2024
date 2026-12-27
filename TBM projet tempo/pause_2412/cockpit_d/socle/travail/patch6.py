p = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/jeu.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
r('''        k = vus.setdefault(n, []); cible = n;''', '''        if abs(hi) < 1e-9 and lo < 0: lo, hi = hi, lo                       # poussoir : 0 % = relache, comme le veulent les gabarits du jeu
        k = vus.setdefault(n, []); cible = n;''')
r('pas = max(1, math.ceil((hi - lo) / 45)) if ch == "rotation" else 1', 'pas = max(1, math.ceil(abs(hi - lo) / 45)) if ch == "rotation" else 1')
r('''    return P, table


# ------------------------------------------------------------------ niveaux de detail''', '''    return P, table


VIB = ("COCKPIT_VIB_X", "COCKPIT_VIB_Y"); VIB_MM = 5.0


def vibration(X, P):
    """Deux noeuds emboites sous la racine, qui portent tout le poste (sauf collisions et occulteur) : translations de -5 a +5 mm, 50 % = repos."""
    Y = {VIB[0]: Noeud(VIB[0], (0, 0, 0)), VIB[1]: Noeud(VIB[1], (0, 0, 0), VIB[0])}
    for n, a in X.items():
        if n not in VIB: Y[n] = a; a.parent = a.parent or VIB[1]
    if not any(p[0] == VIB[0] for p in P):
        for v, e in zip(VIB, np.eye(3)): P.append((v, v, "translation", np.array([0, DUREE]), [-e * VIB_MM * .001, e * VIB_MM * .001]))
    return Y


# ------------------------------------------------------------------ niveaux de detail''')
r('''    if 0 in niveaux: r[0] = ecrit(X, F(0), P, C)''', '''    X = vibration(X, P); table.update({v: dict(noeud=v, genre="translation", bas=-VIB_MM, haut=VIB_MM, repos=50.0, rappel=False, pour_cent={"REPOS": 50.0}) for v in VIB})
    if 0 in niveaux: r[0] = ecrit(X, F(0), P, C)''')
r('''if any(a.prims for a in y.values()): Y = y; r[q] = ecrit(Y, F(q), P)''', '''if any(a.prims for a in y.values()): Y = y; r[q] = ecrit(vibration(dict(Y), P), F(q), P)''')
r('''{n: dict(parent=a.parent, triangles=a.tris(), taille_mm=round(a.taille(), 1), matieres=sorted(a.prims), objets=a.objets) for n, a in X.items()}''', '''{n: dict(parent=a.parent, triangles=a.tris(), taille_mm=round(a.taille(), 1), matieres=sorted(a.prims), objets=a.objets, pivot_m=[round(float(v), 5) for v in a.pivot]) for n, a in X.items()}''')
open(p, "w", encoding="utf-8", newline="\n").write(s); import ast; ast.parse(s); print("jeu.py ok")
p = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/A_LIRE.md"
open(p, "a", encoding="utf-8").write('''
**Réponse du socle, 20 h 53.** Fait dans `jeu.py`, les quatre points :
1. Poussoirs : 0 % = relâché (la course va de 0 à −0,9). Toute position `x` d'un mouvement garde son pour-cent dans `animations.json` (`pour_cent`), et `repos` donne le pour-cent de la position 0.
2. `COCKPIT_VIB_X` puis `COCKPIT_VIB_Y` portent tout le poste, aux niveaux 0 à 3 ; deux animations du même nom, −5 à +5 mm, 50 % = repos. `PANEL_COLLISION`, `WINDSHIELD_COLLISION` et `COCKPIT_OCCULTEUR` restent sous la racine et ne tremblent pas.
3. `noeuds.json` garde `matieres`, et donne en plus `pivot_m` (place du nœud dans le jeu, en mètres).
4. Voyants : noté, force d'origine 5 000 dans la matière `CKP_VOYANTS`.
Un essai de l'export est dans `socle/essai/jeu/` (platine d'essai : quatre commandes) : tu peux y lire la forme exacte des deux fichiers. — `socle`
''')
