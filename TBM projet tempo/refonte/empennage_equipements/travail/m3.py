import sys
F, G = sys.argv[1:3]
def ed(F, L):
    s = open(F, "rb").read().decode("utf-8").replace("\r\n", "\n")
    for x, y in L:
        n = s.count(x)
        if n != 1: raise SystemExit("ARRET %d : %s" % (n, x[:110]))
        s = s.replace(x, y)
    compile(s, F, "exec"); open(F, "wb").write(s.replace("\n", "\r\n").encode("utf-8")); print("ok")
ed(F, [("(z + .035, r + .022), (z + .035, r + .034), (z - .02, r + .034)]", "(z + .035, r + .018), (z + .035, r + .027), (z - .02, r + .027)]"), ("float(th_x(1.0, A_JOINT))", "float(th_x(1.10, A_JOINT))")])
ed(G, [
('def semis(P, N, d, tour=0.0, bande="vis_inox"):\n    """têtes de vis de diamètre d aux points P de normales N : décalcomanies de deux triangles, posées à plat."""',
 'def semis(P, N, d, tour=0.0, bande="vis_peinte_8"):\n    """têtes de vis de diamètre d aux points P de normales N : décalcomanies de deux triangles, posées à plat. Relief seul (lettre H) : tête, cerne et croix gardent la couleur de la matière dessous, antenne peinte ou métal du puits."""'),
('paroi="alu_brosse", fond="fond_vis"', 'paroi="alu_brosse", fond="alu_brosse"'),
('trous=(), rt=0.0, zf=0.0, rond=None, zb=-.05, pas=3, m=10,', 'trous=(), rt=0.0, zf=0.0, rond=None, zb=-.05, pas=3, m=16,'),
('n, R, r, z = 40, .90, .815, .050', 'n, R, r, z = 64, .90, .60, .060'),
('K.fin = "alu_poli_ext"; K.tourne([(R, -.045), (R, .012), (r, z)], n, (0, 4)); return', 'K.tourne([(.812, .046), (.72, .055), (r, z)], n, (0, 8), lisse=True); K.fin = "alu_poli_ext"; K.tourne([(R, -.045), (R, .010)], n, (0, 4)); K.tourne([(R, .010), (.885, .026), (.858, .039), (.812, .046)], n, (0, 5), lisse=True); return'),
('"""disque affleurant : face brossée, large biseau poli,', '"""disque affleurant : face brossée à peine bombée, bord poli arrondi,'),
('d(semis(k.point(q, .055), k.normale(q), .26, 33), "EQ_GRILLE_VIS", "Vis de la grille du condenseur", "[M] ; [E] côtés", (-13, -4, 0), niv=2, atlas="U")', 'd(semis(k.point(q, .055), k.normale(q), .24, 33), "EQ_GRILLE_VIS", "Vis de la grille du condenseur", "[M] ; [E] côtés", (-13, -4, 0), niv=2, atlas="H")'),
('(UT, "EQ_VIS_TOIT", "U",', '(UT, "EQ_VIS_TOIT", "H",'), ('(UV, "EQ_VIS_VENTRE", "U",', '(UV, "EQ_VIS_VENTRE", "H",'),
('p, _ = prise(c); d(p,', 'p, m_ = prise(c); HT.append(pied(m_, rond_de((0, 0), .90, 48), "joint_tole", .03, .6)); d(p,'),
('VIS_GPS, .205, h - .46, haut=.52', 'VIS_GPS, .205, h - .40, haut=.52'), ('tetes(M, VIS_GPS, .34, h - .46, 25)', 'tetes(M, VIS_GPS, .33, h - .40, 25)'),
])
