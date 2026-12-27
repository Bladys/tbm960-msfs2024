S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"
def rempl(f, L):
    t = open(S + f, encoding="utf-8", newline="").read()
    for a, b in L:
        n = t.count(a)
        if n != 1: raise SystemExit("%s : %d fois : %s" % (f, n, a[:90]))
        t = t.replace(a, b)
    open(S + f, "w", encoding="utf-8", newline="").write(t); print("ecrit", f, len(L))

rempl("pieces_capot.py", [
('''# [V] [P] le poli va jusqu'a la couture rivetee, a 0,53 a 0,60 de la demi-largeur de la levre (18:16 a 18:26) ; sur F-HAHF, sa pointe arriere se voit de profil a s 9,2, ce que donne cette largeur ; au dela, flancs peints''',
 '''# [V] [P] le poli va jusqu'a la couture rivetee, a 0,53 a 0,60 de la demi-largeur de la levre (18:16 a 18:26) ; F-HAHF de profil : la pointe arriere du poli est vers s 8, la ou passe le creux a cette largeur ; au dela, flancs peints'''),
('''    """Tole polie du creux entre le cone et la levre, couvre-joint central ; flancs peints, avec une seule couture fine par cote."""''',
 '''    """Tole polie du creux entre le cone et la levre, couvre-joint central ; a chaque bout, bande de recouvrement et ses rivets ; flancs peints au dela."""'''),
('''    p, G, N = bande(np.linspace(-X_COL, X_COL, 25), -.03, .012); p = p''', '''    p, G, N = bande(np.linspace(-X_COL, X_COL, 41), -.03, .012); p = p'''),
('''    for c in (-1, 1):
        p = p + bande(np.linspace(c * 5.95 - .02, c * 5.95 + .02, 3), -.03, .008, fin=EXT)[0]
    p.angle = 50.0; return p
''',
'''    for c in (-1, 1):
        q, G, N = bande(np.linspace(c * (X_COL - .46), c * (X_COL + .02), 5), -.03, .026); p = p + q; L = longueur(G[2]); u = np.linspace(.55, L[-1] - .45, 7)      # recouvrement large d'un demi-pouce, rivets plats au milieu
        for l in u:
            a, b = (np.array([np.interp(l, L, W[2][:, i]) for i in (0, 1, 2)]) for W in (G, N)); p = p + revolution([(-.01, .085), (.006, .082), (.016, .060), (.018, 0)], 12, "tole_polie", seuil=40).T(repere(a + norme(b) * .026, b))
    p.angle = 50.0; return p
'''),
# vis : fond de l'empreinte nettement au-dessus de la peau
('''    return loft([np.array(q) * k for q in (C(.32, -.03), C(.32, .010), C(.235, .046), C(.208, .034), C(.190, .056), E(.056), E(.002))], "visserie", bouts=(False, True), lg=30)''',
 '''    return loft([np.array(q) * k for q in (C(.32, -.03), C(.32, .010), C(.235, .046), C(.208, .034), C(.190, .060), E(.060), E(.020))], "visserie", bouts=(False, True), lg=30)      # le fond de la croix reste a 0,02 in de la peau, dont les facettes montent de 0,01 : dessous, la peinture se voyait dans l'empreinte'''),
# ouies du ventre : plis paralleles aux pixels
('''def tole(A, B, fin, fin_dedans=None, fin_chant=None, ferme=False, dec=0.0):
    """Tole fermee entre deux grilles de points de meme taille : A dehors, B dedans ; ferme : chaque file se referme sur elle-meme."""''',
 '''def tole(A, B, fin, fin_dedans=None, fin_chant=None, ferme=False, dec=0.0, pli=None):
    """Tole fermee entre deux grilles de points de meme taille : A dehors, B dedans ; ferme : chaque file se referme sur elle-meme. pli : colonne qui reste droite dans l'image, pour qu'une arete vive y suive les pixels au lieu de les couper en biais."""'''),
('''u[:, 1:] = np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2), 1); v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))]
    for i in range(m - 1):
        for j in range(nj):''',
 '''u[:, 1:] = np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2), 1); v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))]
    if pli is not None: u = u - u[:, [pli]] + u[-1, pli]
    for i in range(m - 1):
        for j in range(nj):'''),
('''    return tole([r[0] for r in R], [r[1] for r in R], "noir_satin")
''', '''    return tole([r[0] for r in R], [r[1] for r in R], "noir_satin", pli=2)
'''),
])
