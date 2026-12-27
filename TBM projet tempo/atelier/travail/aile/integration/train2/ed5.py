import ch, sys
from remplace import fais
from table import TXT
MO = [
 ('"""Partie souple du flexible de frein', '"""\nfrom math import comb', '''"""Partie souple du flexible de frein du train principal : du collier bleu clair du fut (fixe) a travers l'anneau blanc du compas superieur, boucle libre en S, jusqu'au collier P du bloc dore de l'axe bas (qui suit la fourche).
Longueur constante ; le flexible coulisse dans l'anneau. Poses donnees train SORTI, par rapport au groupe JAMBE au repos. numpy seul.
La boucle : forme d'equilibre d'un tuyau de 12,0 in (flexion la plus faible, rayon d'au moins 1,3 in, bouts pinces, libre dans l'anneau, a cote du fut, des compas et de la bielle de porte), calculee une fois pour toutes tous les 10 % de course. Elle passe a 1,8 px (.08 in) de la boucle de la photo Daher b, amortisseur a .67 ; cette photo est prise de l'avant : le ventre du flexible part vers l'exterieur autant que vers l'avant.
Sur la photo Daher e le collier du fut est 1,3 in plus haut et la boucle remonte derriere le pied du compas : un autre montage, non repris.
Flexible hydraulique du verin : du coude de la valve selectrice, qui bascule avec le corps du verin, au tuyau fixe derriere la poche.'''),
 ("ANNEAU, T_ANNEAU = np.array([2.195", "\nPINCE, T_PINCE", ""),
 ("LONGUEUR = 13.1\n", "LONGUEUR = 12.0                                                                          # [M] photo Daher b ; amortisseur detendu, la corde collier-anneau-collier fait deja 11,65 in\n"),
 ("# enfoncement 0, .1 ... 1 : depart de l'anneau", "_t = np.linspace(0, 1, 91)", "# enfoncement 0, .1 ... 1 : onze noeuds (u, h, d) tous les pouces le long du flexible, entre les deux colliers\n" + TXT + "\n_R = np.linalg.inv(4 * np.eye(11) + np.eye(11, k=1) + np.eye(11, k=-1))                   # courbe lisse par les noeuds, pentes imposees aux deux bouts\n"),
 ("def anneau(v):", "def _hermite(", '''def anneau(v):
    """centre et axe de l'anneau blanc pour un enfoncement v"""
    S = G._coude(H0, B0 + np.array([0, G.COURSE_AMORTI * v, 0]), G.L_COMPAS, (0, 0, 1)); x = np.array([1.0, 0, 0]); s = _u(S - H0); w = np.cross(x, s); w = w if w[2] > 0 or w[1] > 0 else -w
    return H0 + GUIDE[0] * x + GUIDE[1] * s + GUIDE[2] * w, _u(AXE_GUIDE[0] * x + AXE_GUIDE[1] * s + AXE_GUIDE[2] * w)


'''),
 ("def _hermite(", "def _lg(P)", ""),
 ("def courbe(v):", "def _reperes(", '''def courbe(v, m=10):
    """trajet complet, du collier du fut au collier P, m points par pouce"""
    P = np.vstack([DEPART, _regle(v), PINCE + np.array([0, G.COURSE_AMORTI * v, 0])]); a, b = _u(T_DEPART), _u(T_PINCE); D = 3 * (P[2:] - P[:-2]); D[0] -= a; D[-1] -= b; D = np.vstack([a, _R @ D, b]); t = np.linspace(0, 1, m, endpoint=False)[None, :, None]
    p, q, d, e = P[:-1, None], P[1:, None], D[:-1, None], D[1:, None]; return np.vstack([((2 * t ** 3 - 3 * t ** 2 + 1) * p + (t ** 3 - 2 * t ** 2 + t) * d + (3 * t ** 2 - 2 * t ** 3) * q + (t ** 3 - t ** 2) * e).reshape(-1, 3), P[-1:]])


'''),
 ('''    REL = np.array([(2.30, .29, 7.07)''', '''CHEMIN = None''', "") if False else ('''    REL = np.array([(2.30, .29, 7.07), (2.34, .12, 7.41), (2.44, -.29, 8.06), (2.57, -.83, 8.65), (2.70, -1.40, 8.84), (2.83, -2.05, 8.70), (2.95, -2.63, 8.02), (3.07, -3.13, 6.92), (3.20, -3.53, 5.54), (3.32, -4.03, 4.49), (3.42, -4.53, 3.98)])      # boucle relevee sur la photo b\n''', ""),
 ('''    P = courbe(.64); e = np.linalg.norm(REL[:, None] - P[None], axis=2).min(1); print("ecart a la boucle de la photo b :", np.round(e, 2), "moyen %.2f" % e.mean())''', '''    print("ecart a la longueur, tous les 2 %% : %.3f in" % max(abs(_lg(courbe(v)) - LONGUEUR) for v in np.linspace(0, 1, 51)))'''),
]
JA = [
 ("UC, ZC, H_DOIGT = 3.05, 1.00, 2.05 ", "UC, ZC, H_DOIGT = 3.00, 1.40, 2.05 "),
 ("LEVIER = [(-1.72, .42, -.36), (-1.76, .42, -.95), (-2.25, .14, -1.62), _sw(UC - .05, H_DOIGT - .25, ZC + .05)]", "LEVIER = [(-1.72, .46, -.36), (-1.76, .44, -.84), (-2.20, .13, -1.36), _sw(UC - .06, H_DOIGT - .25, ZC + .05)]"),
 ("boudin(L_, .22 - .08 * k, ((0, 1, 0), 1.3)), r=.14); E = P(*LEVIER[3]); f = union(f, cylindre(E + P(0, .20, 0), E - P(0, .235, 0), .235, .05), r=.06)", "boudin(L_, .22 - .10 * k, ((0, 1, 0), 1.3)), r=.14); E = P(*LEVIER[3]); f = union(f, cylindre(E + P(0, .17, 0), E - P(0, .235, 0), .19, .05), r=.06)"),
 ("prof = adouci([(-.3, 12.70), (2.3, 12.66), (4.05, 12.42), _fe[0], _fe[1], _fe[2], _fe[3],", "prof = adouci([(-.3, 12.70), (1.90, 12.70), (2.60, 11.98), (4.58, 10.84), _fe[1], _fe[2], _fe[3],"),
 ("[0, .5, .6, .4, .5, .5, .2, 0, 0, .2, .8, .7, .7, .8, 0], 15)", "[0, .45, .45, .45, .5, .5, .2, 0, 0, .2, .8, .7, .7, .8, 0], 15)      # le dessus descend en biais de 30 degres du collier au coin exterieur [M] N2PD vu exactement de l'arriere (etiquette et collier pour echelle), photo Daher e"),
 ('"JAMBE_FUT", 6600, dep', '"JAMBE_FUT", 7200, dep'),
 ('"JAMBE_FOURCHE", 2750, M=ME)', '"JAMBE_FOURCHE", 2900, M=ME)'),
 ("(.22, .22), (e - .30, .22)" if False else "(e, a - .10), (e, .22), (e - .30, .22), (e - .30, 0)], 28, \"acier_usine\")", "(e, a - .10), (e, .22), (e - .30, .22), (e - .30, 0)], 20, \"acier_usine\")"),
 ("(g, b - .10), (g, .26), (g - .35, .26), (g - .35, 0)], 28, \"acier_usine\")", "(g, b - .10), (g, .26), (g - .35, .26), (g - .35, 0)], 20, \"acier_usine\")"),
 ("(4.76, .16), (4.70, .16), (4.70, 0)], 0, 0, 36, \"acier_usine\", seuil=25)", "(4.76, .16), (4.70, .16), (4.70, 0)], 0, 0, 28, \"acier_usine\", seuil=25)"),
 ("rx([(3.36, .40), (3.36, 1.02), (3.45, 1.02), (3.45, .40)], 0, 0, 36,", "rx([(3.36, .40), (3.36, 1.02), (3.45, 1.02), (3.45, .40)], 0, 0, 24,"),
 ("adouci([(.10, .0), (.10, -.42), (1.05, -.98), (2.16, -.98), (2.16, .0)], [0, .2, .5, .36, .36], 30)", "adouci([(.10, .0), (.10, -.42), (1.12, -1.26), (2.30, -1.26), (2.30, -.10), (2.06, .0)], [0, .2, .5, .42, .3, .2], 30)"),
 ("(2.70, 6.45, 1.75), (3.00, 5.75, 1.18), (3.06, 5.1, 1.0), (UC, 4.32, ZC)]", "(2.66, 6.45, 1.90), (2.94, 5.75, 1.52), (3.01, 5.1, 1.41), (UC, 4.32, ZC)]"),
 ('q = balaye(allege(Q[:i + 1], 9), .26, 7, "tuyau_annele") + balaye(R, np.interp(R[:, 1], [2.6, 3.6, 7.0, 8.2], [.22, .27, .27, .30]) - .04 * (np.arange(k + 1) % 2), 7,', 'q = balaye(allege(Q[:i + 1], 9), .26, 9, "tuyau_annele") + balaye(R, np.interp(R[:, 1], [2.6, 3.6, 7.0, 8.2], [.22, .27, .27, .30]) - .04 * (np.arange(k + 1) % 2), 9,'),
 ('balaye(allege(souple(C2, .3), 11), .175, 8, "gaine_noire")', 'balaye(allege(souple(C2, .3), 9), .175, 10, "gaine_noire")'),
 ("s = np.linspace(0, L_[-1], 2 * MV.N_OS - 1); r = np.interp(s, [4.0, 4.9], R_FLEX); return balaye(np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1), r, 10,", "s = np.linspace(0, L_[-1], 2 * MV.N_OS - 1); r = np.interp(s, [4.0, 4.9], R_FLEX); return balaye(np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1), r, 16,"),
 ('balaye(allege(Q[L_ < L_[-1] - .95], 6, 3.0), R_FLEX[1], 10, "flexible_noir", lg=8.0)', 'balaye(allege(Q[L_ < L_[-1] - .95], 6, 3.0), R_FLEX[1], 16, "flexible_noir", lg=8.0)'),
 ("(.88, 3.74, -.20), (.72, 4.15, -.13), (.84, 4.55, -.10), (.875, 4.82, -.06)]      # [M] photo Daher b ; profondeur [E]", "(.88, 3.74, -.20), (.72, 4.12, -.14), (.80, 4.42, -.11), (.875, 4.635, -.09)]      # [M] photo Daher b ; il finit au ras de la bague du sommet, qui tourne dessous ; profondeur [E]"),
 ('return balaye(A, .17, 9, "flexible_noir") + _bagues_v(A)', 'return balaye(A, .17, 12, "flexible_noir") + _bagues_v(A)'),
 ('return balaye(R, .17, 8, "flexible_noir", lg=8.0) + _bagues_v(Q)', 'return balaye(R, .17, 12, "flexible_noir", lg=8.0) + _bagues_v(Q)'),
 ('''    q = q + balaye(_al(tv([(1.24, .20, 9.6), (1.27, .22, 8.2), (1.22, .24, 7.0), (1.40, .34, 5.8), (1.72, .46, 4.8), (2.06, .52, 4.0), (2.42, .42, 3.0), (2.62, .22, 2.0), (2.78, .10, 1.0), (3.05, .06, .20)])), .22, 9, g)\n''',
  '''    B = _al(tv([(1.24, .20, 9.6), (1.27, .22, 8.2), (1.22, .24, 7.0), (1.40, .34, 5.8), (1.72, .46, 4.8), (2.06, .52, 4.0), (2.42, .42, 3.0), (2.62, .24, 2.0), (2.80, .21, 1.60), (2.96, .19, 1.15), (3.04, .18, .70), (3.05, .18, .20)])); q = q + balaye(B, np.interp((B - G.VERIN_FIXE) @ ZV, [1.15, 1.65], [.13, .22]), 10, g)      # au bout, la gaine s'amincit et coulisse dans le fourreau fixe du puits quand le verin bascule [E]\n'''),
]
PU = [('''    A = tv(3.05, .06, .20); q = balaye(souple([A + P3(.12, -.03, 0), A + P3(-.4, .12, 0), (48.9, -16.45, -164.95), (47.2, -16.35, -165.6),''', '''    A = tv(3.05, .18, .20); t = norme(tv(3.05, .18, -.80) - A); q = revolution([(-.17, .272), (-.17, .30), (.66, .30), (.90, .215), (.90, .19), (.62, .272)], 14, "caoutchouc_noir", ferme=True, seuil=35).T(repere(A, t))      # fourreau : le bout de la gaine du verin y coulisse de .5 in pendant le repli [E]
    q = q + balaye(souple([A + .80 * t, A + 1.35 * t, (48.2, -16.42, -165.15), (47.0, -16.35, -165.65),'''),
      ('(42.0, -16.95, -166.7), (35.9, -17.6, -166.95)], .9), .20, 9, "gaine_noire")', '(42.0, -16.95, -166.7), (35.9, -17.6, -166.95)], .7), .20, 10, "gaine_noire")')]
RO = [("NB, NF, NT = 52, 36, 20 ", "NB, NF, NT = 72, 40, 20 "),
      ('''    R.traits("18 X 5.5", .21, 6.86, -48.5, -33.0, .022, .020)''', '''    if c > 0: return R.p.T(tra(0, 0, ZR) @ FACE[c])                       # le petit texte ne sert que du cote que l'on voit : l'autre flanc est contre la fourche et la porte\n    R.traits("18 X 5.5", .21, 6.86, -48.5, -33.0, .022, .020)''')]
if __name__ == "__main__": fais({"mouv_aile_jambe.py": MO, "pieces_aile_jambe.py": JA, "pieces_aile_puits.py": PU, "pieces_aile_roue_princ.py": RO}, essai="essai" in sys.argv)
