# corrections du premier tour, suite : ligne du bras, moyeu long, entretoise, ecrou en coupelle, budget
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:90]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
r('X0M, X1M = K.MOYEU["entretoise_x"][1], K.FOURCHE["bout_x"]; R_MOYEU = 1.025',
  'X0M, X1M = K.MOYEU["entretoise_x"][0] - .03, K.FOURCHE["bout_x"]; R_MOYEU = 1.025      # moyeu long de 2,74 : ses deux bouts affleurent le rebord de jante et la fourche [P]')
r('''A = np.array([(0, 8.90, 0), (1.2, 8.92, 0), (1.9, 8.90, 0), (2.50, 8.75, 0), (3.02, 8.40, .0), (3.38, 7.98, .01), (3.60, 7.50, .02), (3.72, 6.95, .03), (XB, 6.3, .06), (XB, 5.0, .14), (XB, 3.4, .21), (XB, 1.7, .27), (XB, 0, ZE)]); r = [1.0, 1.0, 1.0, .985, .965, .95, .94, .93, .92, RB, RB, RB, RB]''',
  '''A = np.array([(0, 8.90, 0), (1.2, 8.90, 0), (1.85, 8.90, 0), (2.42, 8.80, 0), (3.03, 8.47, .0), (3.42, 8.08, .01), (3.66, 7.68, .02), (3.82, 7.22, .03), (XB - .02, 6.75, .045), (XB, 6.2, .07), (XB, 5.0, .14), (XB, 3.4, .21), (XB, 1.7, .27), (XB, 0, ZE)]); r = [1.0, 1.0, 1.0, .985, .955, .94, .935, .93, .925, .92, RB, RB, RB, RB]''')
r('evase = capsule((XB, 3.7, .20), (4.02, .75, ZE), RB - .02, .985)', 'evase = capsule((XB, 3.6, .20), (XB + .08, .75, ZE), RB - .02, .97)')
r('f = union(f, cylindre((X0M, YE, ZE), (X1M + .3, YE, ZE), R_MOYEU, .02), r=.36)', 'f = union(f, cylindre((X0M, YE, ZE), (X1M + .3, YE, ZE), R_MOYEU, .03), r=.52)')
r('f = union(f, pave(repere((3.31, YE - .03, ZE + .84), UZ, UX), .92, .62, .44, .025), r=.03)', 'f = union(f, pave(repere((3.01, YE - .03, ZE + .84), UZ, UX), 1.22, .65, .41, .03), r=.02)')
r('f = moins(f, inter(plan((X0M, 0, 0), (1, 0, 0)), plan((0, 1.36, 0), (0, 1, 0))), r=.03)', 'f = moins(f, inter(plan((X0M, 0, 0), (1, 0, 0)), plan((0, 1.36, 0), (0, 1, 0))), r=.025)')
a = s.index("def essieu():"); b = s.index("def boulon_essieu():")
s = s[:a] + '''def essieu():
    """Essieu tubulaire fixe, entretoise doree a collerette contre la fourche, ecrou d'aluminium en coupelle a deux crans cote droit et sa vis de blocage [P] pieces demontees."""
    r = K.MOYEU["axe_r"]; a, b = K.MOYEU["axe_x"]; e = X0M - .015; ri = r + .012
    p = revx([(a + .10, .47), (a + .10, r - .03), (a + .13, r), (b - .10, r), (b - .07, r - .03), (b - .07, .50), (b - .10, .47)], YE, ZE, 32, "acier_nu", ferme=True)
    q = revx([(1.895, ri), (1.895, .69), (1.91, .71), (1.955, .71), (1.99, .76), (e - .15, .955), (e - .135, .985), (e - .02, .985), (e, .965), (e, ri)], YE, ZE, 32, "or_verin", ferme=True)
    ec = revx([(-1.925, ri), (-1.925, .84), (-1.945, .86), (-2.05, .86), (-2.06, .83), (-2.085, .83), (-2.09, .975), (-2.105, .99), (a + .02, .99), (a, .97), (a, .89), (a + .02, .87), (a + .20, .87), (a + .22, .86), (a + .22, .70), (a + .17, .69), (a + .17, ri)], YE, ZE, 40, "alu_brut", ferme=True)
    o = objet((p + q + ec).T(K.T2H), "BAS_ESSIEU", souder=0); T = [objet(boite((a - .1, a + .19), (-.15, .15), (.80, 1.1), "alu_brut").T(K.T2H @ repere((0, YE, ZE), (0, math.sin(t), math.cos(t)), UX)), "c%d" % i) for i, t in enumerate((.6, .6 + math.pi))]
    booleen(o, T); jette(*T); nettoie(o)
    v = objet((tige(.80, .955, .075, 10, "visserie") + six_pans(.20, .05, fin="visserie", z0=.955)).T(K.T2H @ repere((a + .10, YE, ZE), (0, math.sin(.6), math.cos(.6)), UX)), "v", souder=0); return joindre([o, v], "BAS_ESSIEU")


''' + s[b:]
for u, v in (('3.08), "BAS_COLLIER", 5200)', '3.08), "BAS_COLLIER", 4300)'), ('"BAS_JOINT_NOIR", 1500', '"BAS_JOINT_NOIR", 800'), ('1.08), "BAS_COMPAS_HAUT", 5000', '1.08), "BAS_COMPAS_HAUT", 4300'), ('.56), "BAS_COMPAS_BAS", 5000', '.56), "BAS_COMPAS_BAS", 4300'),
             ('"BAS_FOURCHE", 8600', '"BAS_FOURCHE", 7200'), ('"BAS_BOULON_ESSIEU", 700', '"BAS_BOULON_ESSIEU", 420'), ('"BAS_MASTIC_COLLIER", 2600', '"BAS_MASTIC_COLLIER", 1200'), ('"BAS_MASTIC_GENOU", 2600', '"BAS_MASTIC_GENOU", 1300'), ('"BAS_MASTIC_TETE", 2600', '"BAS_MASTIC_TETE", 1200')): r(u, v)
# graisseur ferme a la base
r('return revolution([(0, .115), (.05, .115)', 'return revolution([(0, 0), (0, .115), (.05, .115)')
open(p, "w", encoding="utf-8").write(s); print("ok")
