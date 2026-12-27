from rempl import rempl
rempl("60_champs.py", [
 ('''def fente_air(P, q, l=.13, prof=.18):
    """logement de la fente courbe et de sa bague : largeur 2 l autour de sa ligne, prof sous la paroi"""
''', '''_AIR = [None]


def ligne_air():
    """ligne de la fente courbe, posee exactement sur la paroi de l'embrasure, et normales de la paroi"""
    if _AIR[0] is None:
        A = FENTE_AIR.copy(); n = lambda A: _n2(np.stack([paroi(REL(A + v)) - paroi(REL(A - v)) for v in np.eye(3) * .05], 1))
        for _ in range(4): A = A - paroi(REL(A))[:, None] * n(A)
        _AIR[0] = (A, n(A))
    return _AIR[0]


def _n2(v): return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)


def fente_air(P, q, l=.13, prof=.15):
    """logement de la fente courbe et de sa bague : largeur 2 l autour de sa ligne, prof sous la paroi"""
'''),
 ("A, E = FENTE_AIR[:-1], np.diff(FENTE_AIR, axis=0); d2", "L = ligne_air()[0]; A, E = L[:-1], np.diff(L, axis=0); d2")])
rempl("70_details.py", [
 ("((-1.68, -.03), (-1.64, .009), (-1.47, .011), (-1.395, .0), (-1.36, -.05), (-1.36, -.14), (-1.62, -.14))", "((-1.70, -.03), (-1.655, .018), (-1.47, .022), (-1.395, .01), (-1.36, -.04), (-1.36, -.14), (-1.62, -.14))"),
 ("A = FENTE_AIR; h = np.eye(3) * .05; N = np.stack([paroi(REL(A + v)) - paroi(REL(A - v)) for v in h], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); t = np.gradient", "A, N = ligne_air(); t = np.gradient"),
 ("((.092, -.150), (.092, .008), (.101, .024), (.118, .030), (.150, .024), (.180, -.016), (.125, -.150))", "((.092, -.125), (.092, .008), (.101, .024), (.118, .030), (.150, .024), (.180, -.016), (.125, -.125))"),
 ("for x, z in ((-.105, -.148), (.105, -.148), (.105, -.132), (-.105, -.132))", "for x, z in ((-.105, -.105), (.105, -.105), (.105, -.085), (-.105, -.085))"),
 ("# fente de la poignee de maintien : doublure noire en U, puis bord net de la levre", "# fente de la poignee de maintien : fond noir en retrait de .04 in, devant l'encadrement de la glace, puis bord net de la levre"),
 ("for v, d in ((a + .02, -1.635), (-.065, -1.635), (-.065, -1.915), (b + .03, -1.915), (b + .03, -1.895), (-.085, -1.895), (-.085, -1.655), (a + .02, -1.655))])", "for v, d in ((a + .028, -1.625), (b + .02, -1.915), (b + .16, -1.915), (a + .16, -1.625))])"),
 ('''    l, h = DE.TAILLES["pp_hold_pointe"]; DECORS.append(dict(nom="pp_hold_pointe", sur="PP_BAGUE_BOUTON", o=(MV.BOUTON[0] - .6, MV.BOUTON[1] + 1.015 - h / 2, MV.BOUTON[2]), n=(-1.0, 0, 0), x=(0, 0, 1.0), l=l, h=h, forme="rect", libelle="Pointe rouge de l'étiquette HOLD TO UNLOCK, vers le bouton", ref="[O] planche 088 [P] poignee_porte_pilote"))''',
  '''    for n, c in (("pp_hold_pointe_g", -.5), ("pp_hold_pointe_d", .5)):                  # en deux moities, pour suivre l'arrondi de la bague
        l, h = DE.TAILLES[n]; DECORS.append(dict(nom=n, sur="PP_BAGUE_BOUTON", o=(MV.BOUTON[0] - .6, MV.BOUTON[1] + 1.015 - h / 2, MV.BOUTON[2] + c * l), n=(-1.0, 0, 0), x=(0, 0, 1.0), l=l, h=h, forme="rect", libelle="Pointe rouge de l'étiquette HOLD TO UNLOCK, vers le bouton", ref="[O] planche 088 [P] poignee_porte_pilote"))''')])
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/dessins_fus_porte_pilote.py"; t = open(f, encoding="utf8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:100]); t = t.replace(a, b)
r("pp_hold_pointe=(.622, .325))", "pp_hold_pointe_g=(.311, .325), pp_hold_pointe_d=(.311, .325))")
r('''l, h = TAILLES["pp_hold_pointe"]; t = Toile(l, h); t.poly([(-l / 2, h / 2), (l / 2, h / 2), (0, -h / 2 + .014)], rouge); t.garde("pp_hold_pointe")''', '''l, h = TAILLES["pp_hold_pointe_g"]
    for n, s in (("pp_hold_pointe_g", 1), ("pp_hold_pointe_d", -1)): t = Toile(l, h); t.poly([(-s * l / 2, h / 2), (s * l / 2, h / 2), (s * l / 2, -h / 2 + .014)], rouge); t.garde(n)''')
compile(t, f, "exec"); open(f, "w", encoding="utf8", newline="\n").write(t); print("ok")
