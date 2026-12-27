S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"
t = open(S, encoding="utf-8").read()


def bloc(debut, fin, neuf):
    global t
    i = t.index(debut); j = t.index(fin, i + len(debut)); t = t[:i] + neuf.strip("\n") + "\n\n\n" + t[j:]


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (a[:90], t.count(a)); t = t.replace(a, b)


bloc("def sertissage(", "# ================================================================== 1. bague", '''
def sertissage(M, z, r, n=6, a0=0.0, fin="train_blanc", w=.215, l=.055, h=.026):
    """Coups de sertissage autour d'un roulement : petites levres relevees vers l'exterieur, a faible distance de la bague."""
    q = Piece(); r = r + .010
    for k in range(n):
        a = math.radians(a0 + 360 / n * k); c, s = math.cos(a), math.sin(a); q = q + extrusion([(r, -.012), (r + l, -.03), (r + l, h)], -w / 2, w / 2, fin=fin).T(repere((0, 0, z), (s, -c, 0), (c, s, 0)))
    return q.T(M)
''')
rem('9, fe, seuil=30) + rond(z + d, z + 1.42 * d, .44 * d, 7, fin)', '8, fe, seuil=30) + rond(z + d, z + 1.42 * d, .44 * d, 7, fin)')
# bague, bouchon, butee
rem("y1 -= .012; n = 40", "y1 -= .012; n = 38"); rem('(y + .070, .40), (y + .070, 0)], 28, "train_blanc")', '(y + .070, .40), (y + .070, 0)], 26, "train_blanc")'); rem('(y + .032, .755)], 28, "joint_brun"', '(y + .032, .755)], 26, "joint_brun"')
rem('filetage(.12, .50, .235, 9, f, .095) + bout_tige(za - zb - .05, .14, .117, 9, f, .03)', 'filetage(.12, .50, .235, 8, f, .095) + rond(za - zb - .05, .14, .117, 8, f)'); rem('(.885, .110), (.905, 0)], 10, f, seuil=60)', '(.885, .110), (.905, 0)], 9, f, seuil=60)')
# arbres
rem('(1.29, .235), (1.31, RA), (1.92, RA), (1.93, RA - .014), (2.10, RA - .014), (2.11, RA - .007), (4.545, RA - .007), (4.56, RA - .02), (4.585, RA), (5.18, RA)', '(1.29, .235), (1.31, RA), (1.92, RA), (1.93, RA - .014), (2.10, RA - .014), (2.11, RA - .007), (4.56, RA - .007), (4.585, RA), (5.18, RA)')
rem('fins=["acier_usine"] * 3 + ["acier_poli"] + ["acier_phosphate"] * 2 + ["acier_nu"] * 2 + ["acier_phosphate"] * 2 + ["acier_poli"] + ["acier_usine"] * 3)', 'fins=["acier_usine"] * 3 + ["acier_poli"] + ["acier_phosphate"] * 2 + ["acier_nu"] * 2 + ["acier_phosphate"] + ["acier_poli"] + ["acier_usine"] * 3)')
# reliefs : contours de lettres moins denses ; galets
rem("bmesh.ops.dissolve_limit(bm, angle_limit=.02,", "bmesh.ops.dissolve_limit(bm, angle_limit=.03,")
rem('(h - .60, .333), (h - .60, 0)], 20, "train_blanc"', '(h - .60, .333), (h - .60, 0)], 20, "train_blanc"')
rem('''revolution([(y0, 0), (y0, r - .02), (y0 + .015, r + .012), (y0 + .055, r + .012), (y0 + .075, r - .028), (y0 + .11, r), (y1 - .025, r), (y1, r - .02), (y1, 0)], 22, f, seuil=30, fins=["acier_nu"] * 3 + ["acier_phosphate"] * 2 + [f] * 3)''', '''revolution([(y0, 0), (y0, r - .02), (y0 + .015, r + .012), (y0 + .055, r + .012), (y0 + .08, r - .024), (y0 + .11, r), (y1 - .02, r), (y1, r - .02), (y1, 0)], 20, f, seuil=30, fins=["acier_nu"] * 3 + ["acier_phosphate"] * 2 + [f] * 3)''')
rem('+ bout_tige(.1, .30, .095, 8, "acier_usine", .02) + rond(-.20, .20, .024, 5, "inox")', '+ rond(.1, .30, .095, 7, "acier_usine") + rond(-.20, .20, .024, 4, "inox")')
# chapes : l'axe est solidaire de la bielle, son trou n'est jamais visible
rem("[_fente(.265, 1.10, .13, fin).T(M), _trou(.125, fin).T(M)]", "[_fente(.265, 1.10, .13, fin).T(M)]"); rem("[extrusion(dedans, -.8, .8, fin=fin).T(ZX).T(M), _trou(.155, fin).T(M)]", "[extrusion(dedans, -.8, .8, fin=fin).T(ZX).T(M)]"); rem("[_fente(.265, 1.05, .20, fin).T(M), _trou(.155, fin).T(M)]", "[_fente(.265, 1.05, .20, fin).T(M)]")
rem('(1.51, .365), (1.61, .262), (1.71, .180), (1.80, .140), (1.88, .128), (1.88, 0)], 20, fin, seuil=40)', '(1.51, .365), (1.61, .262), (1.72, .174), (1.87, .128), (1.87, 0)], 18, fin, seuil=40)'); rem("_joues(e, .324, .387, .208, 1.29, fin=fin)", "_joues(e, .324, .387, .208, 1.29, n=9, fin=fin)")
rem('(1.23, .168), (1.32, .142), (1.32, 0)], 18, fin); bout = extrusion(enveloppe([(0, -.15, .335), (0, 3, .335)], 26)', '(1.23, .168), (1.32, .142), (1.32, 0)], 16, fin); bout = extrusion(enveloppe([(0, -.15, .335), (0, 3, .335)], 22)')
rem('(Z_JOINT, .675), (Z_JOINT, 0)], 24, fin, seuil=30)', '(Z_JOINT, .675), (Z_JOINT, 0)], 22, fin, seuil=30)'); rem('(1.79, .17), (1.92, .155), (1.92, 0)], 22, fin, seuil=30)', '(1.79, .17), (1.92, .155), (1.92, 0)], 20, fin, seuil=30)')
rem('revolution([(-.05, 0), (-.05, d), (h * .5, d), (h, d * .55), (h, 0)], 8, fin, seuil=60)', 'revolution([(-.03, 0), (-.03, d), (h * .7, d * .85), (h, 0)], 8, fin, seuil=75)')
rem('q = filetage(1.85, 2.40, .25, 8, "acier_nu")', 'q = filetage(1.85, 2.40, .25, 8, "acier_nu", .14)'); rem('revolution(pr, 20, "train_blanc", seuil=30).T(M)))', 'revolution(pr, 18, "train_blanc", seuil=30).T(M)))')
rem('O_, p + revolution(pr, 18, "train_blanc", seuil=30).T(M) + b)', 'O_, p + revolution(pr, 16, "train_blanc", seuil=30).T(M) + b)'); rem('(l, .215), (l, ri)], 16, "acier_usine", ferme=True, seuil=40)', '(l, .215), (l, ri)], 14, "acier_usine", ferme=True, seuil=40)')
# relais
rem("roulement(R, e, r, ri, n=18)", "roulement(R, e, r, ri, n=17)")
# tube
rem('(zc - .53, rt + .012)], 24, "mastic_creme"', '(zc - .53, rt + .012)], 20, "mastic_creme"'); rem('(4.16, rt), (zc - .50, rt), (zc - .50, 0)], 20, "chrome"', '(4.16, rt), (zc - .50, rt), (zc - .50, 0)], 18, "chrome"'); rem('(.21, .105), (.33, .085), (.33, 0)], 12,', '(.21, .105), (.33, .085), (.33, 0)], 10,'); rem('revolution([(-.06, 0), (-.06, .22), (.08, .215), (.08, 0)], 12,', 'revolution([(-.06, 0), (-.06, .22), (.08, .215), (.08, 0)], 10,')
# amortisseur
rem('["cadmium_jaune"] * 2 + ["acier_usine"] * 3; p = p + revolution(P, 18,', '["cadmium_jaune"] * 2 + ["acier_usine"] * 3; p = p + revolution(P, 17,'); rem('(h3, .125), (h3, 0)], 18, "acier_chaud"', '(h3, .125), (h3, 0)], 16, "acier_chaud"'); rem('(f + .03, .175), (f + .03, 0)], 18, "anodise_gris"', '(f + .03, .175), (f + .03, 0)], 17, "anodise_gris"')
# fontes
rem('"g", 1060, pas=.042, vif=.03)', '"g", 1020, pas=.042, vif=.03)'); rem('"g", 1000, pas=.042, vif=.03)', '"g", 960, pas=.042, vif=.03)'); rem('"g", 1500, pas=.042, vif=.03)', '"g", 1420, pas=.042, vif=.03)'); rem('"DIR_CAME", 2050, pas=.042)', '"DIR_CAME", 1980, pas=.042)'); rem('"DIR_SUPPORT_RELAIS", 760,', '"DIR_SUPPORT_RELAIS", 720,')
open(S, "w", encoding="utf-8", newline="\n").write(t); print(len(t.splitlines()))
