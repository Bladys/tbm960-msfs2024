"""refonte14 : trois vis identiques au socle (empreintes de tete visibles autour des trois trous), alesage de l'amortisseur elargi, bout de la chape avant du tube chanfreine et tete plus basse."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("""    for i, (a, b) in enumerate(TROUS_BRIDE):                                                    # deux vis a tete six pans, une vis noyee affleurante [C]
        p = p + (revolution([(h - .02, 0), (h - .02, .195), (h + .010, .19), (h + .012, .13), (h - .010, .115), (h - .010, 0)], 12, "acier_usine", seuil=30) if i == 1 else six_pans(.4375, .15, fin="visserie").T(tra(0, 0, h + .046) @ rot("Z", 11 + 23 * i)) + rondelle(h + .002, .25, .046, 12)).T(vert(x + a, z + b))
""", """    for i, (a, b) in enumerate(TROUS_BRIDE):                                                    # une vis par trou, empreintes de tete de 0,43 autour des trois trous [C] ; forme des tetes [E]
        noyee = i == 2 and K.DIR_LIAISON["y"] > 25.2                                            # la bielle de liaison de K, trop haute, passerait a travers la tete de la vis avant quand le train est rentre
        p = p + (revolution([(h - .02, 0), (h - .02, .195), (h + .006, .19), (h + .008, .13), (h - .010, .115), (h - .010, 0)], 12, "acier_usine", seuil=30) if noyee else six_pans(.4375, .15, fin="visserie").T(tra(0, 0, h + .034) @ rot("Z", 11 + 23 * i)) + rondelle(h + .002, .222, .034, 12)).T(vert(x + a, z + b))
""")
r("(f + .03, .175), (f + .03, .124), (fond, .124), (fond, 0)], 16,", "(f + .03, .180), (f + .03, .145), (fond, .145), (fond, 0)], 16,")
r("E_LIAISON, E_U, E_RESSORT = .46, .365, .40 ", "E_LIAISON, E_U, E_RESSORT = .46, .365, .385")
r("axe_chape(E_RESSORT, .28, .075, True)", "axe_chape(E_RESSORT, .28, .058, True)")
r("""    return _usine(c.T(M), [_fente(.265, 1.05, .20, fin).T(M)], [], [extrusion(d + [(-y, z) for y, z in d[::-1]], -e, e, fin=fin).T(ZY).T(M)])
""", """    biais = [(-.70, e - .085), (-.34, e), (-.34, e + .3), (-.70, e + .3)]                           # bout des joues aminci en biais : il passe sous le verin a fond de braquage [E]
    return _usine(c.T(M), [_fente(.265, 1.05, .20, fin).T(M)] + [extrusion([(z, s * x) for z, x in biais], -.9, .9, fin=fin).T(ZX).T(M) for s in (1, -1)], [], [extrusion(d + [(-y, z) for y, z in d[::-1]], -e, e, fin=fin).T(ZY).T(M)])
""")
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
