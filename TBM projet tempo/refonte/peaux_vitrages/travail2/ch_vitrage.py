L = [
# joints noirs unis : l'image est etiree 60 fois le long du joint
('p.uv = [[((x - 500 * math.floor(x / 500)) * 25.4 / b["tuile_mm"],', 'e = 1 / 60 if bande == "joint_lisse" else 1.0      # elastomere mat et uni : etiree le long du joint, l\'image n\'y fait plus de cordage\n    p.uv = [[((x - 500 * math.floor(x / 500)) * e * 25.4 / b["tuile_mm"],'),
# coins plus ronds
('c = leger(k, courbe(c), .010, 3.2, plan=.006)', 'c = leger(k, courbe(c), .008, 3.2, plan=.0025)'),
('b = leger(k, courbe(c), .014, 3.6, plan=.006)', 'b = leger(k, courbe(c), .010, 3.2, plan=.0025)'),
('JOINT_PILOTE = [(.032, .006), (-.100, -.010), (-.122, -.37)]', 'JOINT_PILOTE = [(.055, .006), (-.092, -.010), (-.122, -.37)]'),
# hublots : glace du dehors claire, fond sombre
('verre(k, leger(k, T.decale(c, -.10), .010, 3.5), -.33, -.030, (1.7, 3.4), 1)])', 'verre(k, leger(k, T.decale(c, -.10), .010, 3.5), -.33, -.030, (1.7, 3.4), 1, "vitre")])'),
('"""glace d\'un hublot : vitre exterieure bombee, et vitre', '"""glace d\'un hublot : vitre exterieure bombee, claire (a travers elle se lisent la tranche grise et le second filet), et vitre'),
('CADRE_H, ["noir_mat"] + ["cadre_porte_gris"] * 5)', 'CADRE_H, ["noir_mat"] * 6)'),
# borniers du degivrage
('x0, x1 = xb + .38, xb + 3.60; bo = K0.dessus(X.rect(x1 - x0, 2.10, .12, (x0 + x1) / 2, ab - 1.15, 90))', 'x1 = xb + 3.60; bo = K0.dessus(X.rect(2.70, 1.60, .34, xb + 1.85, ab - 1.12, 22.5))'),
('plaque(K0, bo * g, -.98, -.60, .06, "plastique_blanc")', 'plaque(K0, bo * g, -.72, -.60, .03, CREME)'),
('z = K0.point(K0.dessus([(xb + 1.22, ab - .62), (xb + .92, ab - .66), (xb + .80, ab - .98), (xb + .92, ab - 1.30), (xb + 1.22, ab - 1.34)]) * g, -.565); p = p + X.cable(list(z), .045, 5, "gaine_noire", pas=.7)',
 'z = K0.point(K0.dessus([(xb + 1.05, ab - 1.40), (xb + 1.40, ab - .98), (xb + 1.95, ab - .82), (xb + 2.55, ab - .95), (xb + 3.05, ab - .98), (xb + 3.62, ab - .86)]) * g, -.572); p = p + X.cable(list(z), .020, 5, "gaine_noire", pas=.16)      # un seul fil fin, d\'une tete a l\'autre puis jusqu\'a la barre\n        for M in T.reperes(K0, K0.dessus([(xb + 1.05, ab - 1.40), (xb + 2.55, ab - .95)]) * g, -.60): p = p + revolution([(-.02, 0), (-.02, .13), (.022, .13), (.040, .11), (.040, 0)], 14, "visserie").T(M)'),
('z = K0.point(K0.dessus([(xb + .9, ab - 1.0), (xb + 2.9, ab - 1.0)]) * g, -.95)', 'z = K0.point(K0.dessus([(xb + .9, ab - 1.0), (xb + 2.9, ab - 1.0)]) * g, -.70)'),
('borniers pales pres du montant avec leur boucle de fil,', 'borniers minces a coins ronds pres du montant, un fil fin relie leurs deux tetes a la barre ;'),
]
