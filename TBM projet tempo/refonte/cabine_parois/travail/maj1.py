import json, os
B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_parois/src/"
def rem(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(B + f, "w", encoding="utf-8", newline="\n").write(s); compile(s, f, "exec") if f.endswith(".py") and not f.startswith("bloc") else None
rem("dessins_fus_cabine_parois.py", [("rangee=(5.10, .30))", "rangee=(5.10, .30), grille_hp=(6.60, 3.60))"),
 ("""lmax=None) if False else""", "") if False else ("""AND LANDING", .115, noir, A, 4.85); t.garde()""", """AND LANDING", .115, noir, A, 4.85); t.garde()
    # ---- haut-parleur : fentes fines de l'avant vers l'arriere, dans un hexagone allonge [M] F-HAHF
    t = Toile("grille_hp", .5); gris = (58, 52, 46, 205)
    for i in range(33):
        x = (i - 16) * .197; h = 1.72 if abs(x) < 2.1 else 1.72 - (abs(x) - 2.1) / 1.08 * 1.10; t.trait([(x, -h), (x, h)], .058, gris)
    t.garde()""")])
rem("pieces_fus_cabine_parois.py", [
 ("POCHES = (8.27, -152.5)                            # cuvettes creme de l'entree, 79 x 28 mm [M]", "POCHES = (8.05, -154.9)                            # cuvettes creme de l'entree, 79 mm de large [M], 66 mm de long [M +-15 mm]"),
 ("carre(s * POCHES[0], POCHES[1], 3.1, 1.1, .35, .18)", "carre(s * POCHES[0], POCHES[1], 3.1, 2.6, .55, .22)"),
 ("[(0, 0), (.028, -.012), (.052, -.050), (.068, -.33), (.115, -.42), (.20, -.455)], {}) for i in range(2)])\n    for _, i in R[-2:]: fond(A, i, (0, -1.0, 0), SABLE)", "[(0, 0), (.030, -.010), (.200, -.150), (.235, -.47), (.300, -.545), (.42, -.575)], dict(seuil=38)) for i in range(2)])          # levre en biseau, puis paroi\n    for _, i in R[-2:]: fond(A, i, (0, -1.0, 0), SABLE)"),
 ("PLAF = (7.3, -164.5)", "PLAF = (7.3, -164.8)"),
 ('pose(y_ent, 0.0, -151.4, 3.4)', 'pose(y_ent, 0.0, -155.2, 3.0)'),
 ('''    """plafonnier rond : cerclage poli et diffuseur depoli legerement bombe ; rend (cerclage, diffuseur)"""
    return revolution([(-.10, r), (.045, r), (.085, r - .035), (.095, r - .085), (.060, r - .135), (-.01, r - .150)], n, "inox_poli").T(M), revolution([(-.01, r - .150), (.035, r - .33), (.060, r - .70), (.072, 0)], n, "eclairage").T(M)''',
  '''    """plafonnier rond [M] N960MR, F-HAHF : cerclage poli, large anneau lumineux, disque central mat. Rend (cerclage et disque, anneau lumineux)"""
    q = .62 * r; return revolution([(-.10, r), (.045, r), (.085, r - .035), (.095, r - .085), (.060, r - .135), (-.01, r - .150)], n, "inox_poli").T(M) + revolution([(.035, q), (.070, q - .012), (.080, q - .060), (.086, 0)], n - 8, "plastique_blanc").T(M), revolution([(-.01, r - .150), (.035, r - .33), (.045, q)], n - 8, "eclairage").T(M)'''),
])
rem("bloc_cadre.py", [("    k, c = F.contour(nom); _, C, R, v = _bords(nom); G = []\n", "    k, c = F.contour(nom); _, C, R, v = _bords(nom); G = []; cr = CREME if nom in (\"F3\", \"R2\") else \"zp_lisse\"          # F3 et R2 sont entoures par les garnitures de la porte et de l'issue : leur teinte est la leur\n"),
 ("plan=.016), CADRE_H[:2], [CREME])", "plan=.016), CADRE_H[:2], [cr])"), ("[(-.32, -.53)] + CADRE_H[2:], [CREME, GRIS])", "[(-.32, -.53)] + CADRE_H[2:], [cr, GRIS])"), (".72, 1.0]), [CREME] * 3))", ".72, 1.0]), [cr] * 3))")])
F = '''    # cabine_parois : garnitures hautes, plafond, arche (noms en zp_ : ranges apres les autres, ils ne decalent aucun numero de finition)
    "zp_sable": ((.610, .533, .418), .58, 0, .02, .04, ((.30, .26, .20), 0), .08, "garniture sable des parois hautes et du plafond"),
    "zp_lisse": ((.610, .533, .418), .47, 0, .02, .04, ((.30, .26, .20), 0), .06, "embrasure lisse des hublots"),
    "zp_doublure": ((.0200, .0190, .0180), .60, 0, .05, .05, ((.04, .04, .04), 0), .05, "fond sombre des joints"),
    # fin cabine_parois
'''
v = '    # vitrages et feux (matieres sans texture : atlas "V" et "L")\n'; json.dump([[v, F + v]], open(B + "finitions.py.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
P = '''def _parois(F):
    """garnitures hautes, plafond et arche (module cabine_parois). Leurs finitions zp_ n'ont pas de numero : on les reconnait a leur teinte sable, en avant de la soute. Marbrure a peine visible, brillance qui varie d'un panneau a l'autre, ombre brune et mince au fond des joints et des plis."""
    m = (F.num < 0) & ~F.vide & (F.orm[..., 2] < .10) & (np.abs(F.c[..., 0] - .610) < .04) & (np.abs(F.c[..., 2] - .418) < .04)
    if (m & (F.P[..., 2] > -170)).sum() < 100: return
    a, b = br(F, m, .8, 3, 171), br(F, m, 9.0, 3, 172); F.c[m] *= (1 + .010 * np.clip(a[m], -2, 2) + .012 * np.clip(b[m], -2, 2))[:, None]; F.orm[..., 1][m] = np.clip(F.orm[..., 1][m] + .012 * np.clip(a[m], -2, 2) + .020 * np.clip(b[m], -2, 2), .3, .8); creux(F, m, .20, (.300, .238, .170), .56, 173, 1.0)
# fin _parois


'''
a = "def cabine(F):\n    _meubles(F); _cabine(F, 141);"; json.dump([[a, P + "def cabine(F):\n    _meubles(F); _parois(F); _cabine(F, 141);"]], open(B + "patine_fus.py.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
