from retouche import *
f = Texte("collisions/volumes.py")
f.r('CONNUS = ("TBM960_FUSELAGE", "TBM960_CAPOT",', 'CELLULE = ("TBM960_FUSELAGE", "TBM960_EMPENNAGE", "TBM960_PORTES")      # le fuselage, en trois modeles de meme origine : une seule peau a relever (TBM960_CABINE n\'a pas de volume : le plancher est dans la coque)\nCONNUS = CELLULE + ("TBM960_CAPOT",')
f.r('''    """Triangles visibles d'un modele (LOD0) dans une pose, en pouces ; coupes par un plan et bords de coupe."""
''', '''    """Triangles visibles d'un modele, ou de plusieurs de meme origine (LOD0), dans une pose, en pouces ; coupes par un plan et bords de coupe."""
''')
f.r('m = lu(modele); T = [X[I] / PO for n, c, ma, X, I in m.morceaux(pose) if garde(n) and', 'T = [X[I] / PO for m in ([modele] if isinstance(modele, str) else modele) for n, c, ma, X, I in lu(m).morceaux(pose) if garde(n) and')
f.r('''def fuselage(J):
    dehors = lambda n: n in ("FUSELAGE_MESH", "PORTE_CABINE_MESH",''', '''def fuselage(J):
    """Trois modeles se partagent les volumes : TBM960_FUSELAGE la coque, ses ouvertures toujours decoupees, et le cone ; TBM960_PORTES les panneaux et les marches ; TBM960_EMPENNAGE la derive, les plans et les gouvernes.
    Le jeu choisit le niveau de chaque module a part : aucun volume ne depend donc de ce que montre le voisin."""
    quoi = J.racine[7:]; dehors = lambda n: n in ("FUSELAGE_MESH", "EMPENNAGE_MESH", "PORTES_MESH", "PORTE_CABINE_MESH",''')
f.r('''    p = Peau("TBM960_FUSELAGE", dehors); fixe = J.racine; N = 22; large = [(-75, 32), (-225, 32), (-245, 25), (-273, 22)]
    simple = not (J.a("PORTE_CABINE") or J.a("PORTE_PILOTE")); ouvrants = {}
''', '''    p = Peau(CELLULE, dehors); fixe = J.racine; N = 22; large = [(-75, 32), (-225, 32), (-245, 25), (-273, 22)]
''')
f.r('''        ni = len(C)
        if simple:
            M = np.stack([np.broadcast_to(centre(C)[:, None], C.shape), C], 2); return [grille(M, tour=True)]
        M = np.stack(''', '''        ni = len(C); M = np.stack(''')
f.r('''            if J.a(porteur):
                S[i0:i1, j0:j1, 1] = False
                if porteur not in PANNEAUX: PANNEAUX[porteur] = panneau(p, B, i0, i1, j0, j1, *decoupe, large)
                J.met(porteur, PANNEAUX[porteur])
        return [grille(M, S, tour=True)]
''', '''            S[i0:i1, j0:j1, 1] = False
            if quoi == "PORTES":                                                  # noeud absent (niveau eloigne) : panneau ferme, porte par la racine
                if porteur not in PANNEAUX: PANNEAUX[porteur] = panneau(p, B, i0, i1, j0, j1, *decoupe, large)
                J.met(porteur, PANNEAUX[porteur], sinon=fixe)
        return [grille(M, S, tour=True)] if quoi == "FUSELAGE" else []
''')
i = f.t.index("        # quilles ventrales\n        P = []"); j = f.t.index("    for v in solides: J.met(fixe, v)\n\n    # escalier, marches"); quilles = f.t[i:j]; f.t = f.t[:i] + f.t[j:]
f.r('''    # cone de queue, plein
    q = Peau("TBM960_FUSELAGE", lambda n: n == "FUSELAGE_MESH"); st =''', '''    # cone de queue, plein
    q = Peau(CELLULE, lambda n: n in ("FUSELAGE_MESH", "EMPENNAGE_MESH")); st =''')
f.r('''    # derive et direction : stations en hauteur''', '''    if quoi == "FUSELAGE":
        for s in (1, -1):
''' + "".join("    " + l for l in quilles.splitlines(True)) + '''        for v in solides: J.met(fixe, v)
        return

    # derive et direction : stations en hauteur''')
f.r('d = Peau("TBM960_FUSELAGE", lambda n: n in ("QUEUE_DIRECTION_MESH", "QUEUE_TAB_DIR_MESH"))', 'd = Peau(CELLULE, lambda n: n in ("QUEUE_DIRECTION_MESH", "QUEUE_TAB_DIR_MESH")); solides = []')
f.r('g = Peau("TBM960_FUSELAGE", lambda n: n in ("QUEUE_PROFONDEUR_%s_MESH"', 'g = Peau(CELLULE, lambda n: n in ("QUEUE_PROFONDEUR_%s_MESH"')
i = f.t.index("    # derive et direction : stations en hauteur"); j = f.t.index("    # escalier, marches, rampe et marchepied pilote"); emp = f.t[i:j]      # empennage : un bloc a lui
f.t = f.t[:i] + "    if quoi == \"EMPENNAGE\":\n" + "".join(("    " + l if l.strip() else l) for l in emp.rstrip("\n").splitlines(True)) + "\n        return\n\n" + f.t[j:]
f.r('    if q == "FUSELAGE": fuselage(J)\n', '    if modele in CELLULE: fuselage(J)\n')
f.fin()
f = Texte("cable_suspendu.py")
f.r('sys.path[:0] = [ICI] + [os.path.join(ICI, "..", "..", "atelier", d) for d in ("gpu", "commun")]', '_A = next((a for a in (os.path.join(ICI, *[".."] * k, "atelier") for k in (2, 3)) if os.path.isdir(os.path.join(a, "gpu"))), ""); sys.path[:0] = [ICI] + [os.path.join(_A, d) for d in ("gpu", "commun")]      # le meme atelier sert a l\'avion et a sa copie de travail')
f.fin()
