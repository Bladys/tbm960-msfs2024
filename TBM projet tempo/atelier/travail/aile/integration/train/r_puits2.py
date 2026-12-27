R = [
('''import cotes_aile as G
import tolerie as T
from fonte import''', '''import cotes_aile as G
import mouv_aile_jambe as MJ                                                          # bout fixe du flexible du verin
import tolerie as T
from fonte import'''),
# coque : les deux faces d'un quadrilatere gauche se coupent en triangles suivant la meme diagonale
('''    for k in range(4):
        for i in range(n - 1): j = (k + 1) % 4; F.append((k * n + i, k * n + i + 1, j * n + i + 1, j * n + i)); U.append([(L[i], H[k][i]), (L[i + 1], H[k][i + 1]), (L[i + 1], H[k + 1][i + 1]), (L[i], H[k + 1][i])])''',
 '''    for k in range(4):                                                                # les deux grandes faces, gauches, sont coupees suivant la meme diagonale : sans cela celle de derriere perce celle de devant
        for i in range(n - 1):
            j = (k + 1) % 4; s = (k * n + i, k * n + i + 1, j * n + i + 1, j * n + i); u = ((L[i], H[k][i]), (L[i + 1], H[k][i + 1]), (L[i + 1], H[k + 1][i + 1]), (L[i], H[k + 1][i]))
            for t in {0: ((0, 1, 2), (0, 2, 3)), 2: ((0, 1, 3), (1, 2, 3))}.get(k, ((0, 1, 2, 3),)): F.append(tuple(s[m] for m in t)); U.append([u[m] for m in t])'''),
# oreille de l'equerre : reculee de la bielle, contre la rondelle de l'axe
('''e = enveloppe([(c[1], c[2], .33), (c[1] - .62, .10, .08), (c[1] + .22, .10, .08)], 14); q = q + bloc(e, -.86, -.68, .03, LAQUE, bas=.03).T(M @ YZ)''',
 '''e = enveloppe([(c[1], c[2], .29), (c[1] - .62, .10, .08), (c[1] + .22, .10, .08)], 14); q = q + bloc(e, -.72, -.566, .03, LAQUE, bas=.03).T(M @ YZ)'''),
# bielle : embout noir a oeil du cote du fut
('''    """chape qui enjambe le bloc cadmie du fut, tube d'acier, carre et manchon clairs, bague noire, embout d'acier [M] photo Daher b pour le bout visible, [E] cote fut ; les faces perdues dans une autre piece ne sont pas dessinees. La rotule de l'embout est avec la porte"""
    q = Piece(); r = G.D_AXES["bielle"] / 2; c = enveloppe([(0, 0, .30), (.72, 0, .25)], 14); hexa = lambda R, z0, z1, i, f="acier_usine": revolution([(z0, i), (z0, R - .03), (z0 + .03, R), (z1 - .03, R), (z1, R - .03), (z1, i)], 6, f, seuil=20)
    for s in (-1, 1): q = q + gradins([(x, -y * s) for x, y in c], [(0, .335), (0, .42), (.03, .45)], "cadmium_jaune", dessous=True).T(MB @ (ZX if s > 0 else ZX @ rot("X", 180)))
    q = q + boite((-.45, .45), (-.25, .25), (.62, .90), "cadmium_jaune", .05).T(MB); L = LB
    t = revolution([(.89, .21), (1.02, .19), (1.02, .12)], 14, "cadmium_jaune") + hexa(.26, 1.03, 1.20, .12) + revolution([(1.19, .17), (L - 1.42, .17)], 12, "acier_usine")''',
 '''    """embout noir a oeil pris entre les joues de la chape cadmiee du fut et son contre-ecrou brun dore [M] photo Daher e, [P] photo Daher b ; tube d'acier, carre et manchon clairs, bague noire, embout d'acier [M] photo Daher b pour le bout visible. Les faces perdues dans une autre piece ne sont pas dessinees ; les noyaux des deux rotules sont avec le fut et avec la porte"""
    L = LB; F = MB @ repere((0, 0, 0), UX, UY); q = revolution([(-.12, .264), (-.12, .40), (-.09, .435), (.09, .435), (.12, .40), (.12, .264)], 20, "noir_satin", ferme=True, seuil=30).T(F)
    t = revolution([(.38, .11), (.47, .145), (.60, .19), (.68, .205), (1.36, .205)], 12, "noir_satin", seuil=50) + revolution([(1.34, .13), (1.34, .27), (1.37, .30), (1.56, .30), (1.59, .27), (1.59, .16)], 6, "bronze", seuil=20) + revolution([(1.58, .17), (L - 1.42, .17)], 12, "acier_usine")'''),
('''    F = MB @ repere((0, 0, 0), UX, UY); q = q + (vis(.24, .02, .23, .15, "acier_usine").T(tra(0, 0, .45)) + vis(.24, .02, .23, .15, "cadmium_jaune", .13, .08).T(tra(0, 0, -.45) @ rot("X", 180))).T(F)
    for s in (-1, 1): q = q + revolution([(.275, r - .004), (.345, r - .004)], 10, "acier_usine").T(F @ repere((0, 0, 0), (0, 0, s)))
    return garde_sens(q)''', '''    return garde_sens(q)'''),
('''ZX = np.array([[0, 0, 1.0, 0], [0, -1.0, 0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])      # contour (z, -y) extrude suivant x
''', ''),
# tuyau hydraulique : il part du flexible souple du verin, plus pres de la poche
('''    A = tv(2.80, -.44, -1.93); g = "alu_brosse"; q = ecrou_tuyau(A + P3(-.02, 0, 0), (-1, 0, 0), .15) + balaye(coude([A + P3(-.3, 0, 0), (46.6, -17.02, -165.32), (45.0, -17.3, -166.52), (41.0, -17.8, -166.78), (35.9, -18.4, -167.0)], .6, 30), .13, 8, g)''',
 '''    d = MJ.T_TUYAU_V; A = MJ.TUYAU_V + d * .56; g = "alu_brosse"; q = ecrou_tuyau(A, d, .15) + balaye(coude([A + d * .3, (45.45, -16.86, -165.70), (44.7, -17.26, -166.50), (41.0, -17.8, -166.78), (35.9, -18.4, -167.0)], .6, 30), .13, 8, g)'''),
('''(((44.0, -17.43, -166.6), (-1, -.12, -.06), (0, 0, -1))''', '''(((43.4, -17.45, -166.60), (-1, -.14, -.075), (0, 0, -1))'''),
('''"PORTE_BIELLE", p_bielle(), "BIELLE_PORTE", "Bielle réglable qui entraîne la porte de jambe", "[M] longueur ; [P] photo Daher b"''', '''"PORTE_BIELLE", p_bielle(), "BIELLE_PORTE", "Bielle réglable qui entraîne la porte de jambe", "[M] longueur et bout visible : photo Daher b ; [P] embout noir : photo Daher e"'''),
]
