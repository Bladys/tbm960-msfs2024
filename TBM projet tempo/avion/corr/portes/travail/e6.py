from rempl import rempl
rempl("mouv_fus_porte_cabine.py", [
 ('LEV_INT = dict(p=(22.7632, 10.2000, -219.1000), x=(0.04705, 0.01821, 0.99873), n=(0.99628, 0.07146, -0.04824))', 'LEV_INT = dict(p=(22.7371, 10.5500, -219.1000), x=(0.04674, 0.01819, 0.99874), n=(0.99587, 0.07708, -0.04801))'),
])
rempl("pieces_fus_porte_cabine.py", [
 # --- voyants
 ("PAS_B, L_B = .25, .125                                          # hachures des voyants : pas et largeur des bandes\n",
  "PAS_B, L_B, L_FIXE, L_ROUGE = .25, .125, .165, .105             # hachures des voyants : pas ; demi-pas ; bandes blanches fixes, plus larges que les bandes rouges qu'elles cachent porte verrouillee\n"),
 ('def voyant(M_, r, zt, zr, ri=None):\n', 'def voyant(M_, r, zt, zr, ri=None, rg=None, zg=None):\n'),
 ('zt : dessus du tube, zr : plaque."""', 'zt : dessus du tube, zr : plaque ; rg, zg : rayon et faces de la glace."""'),
 ('g = extrusion(cercle(0, 0, ri - .012, 16), zt - .10, zt - .06, fin="verre_feu"); M45 = rot("Z", 45); f = Piece()\n', 'g = extrusion(cercle(0, 0, rg or ri - .012, 24), *(zg or (zt - .10, zt - .06)), fin="verre_feu"); M45 = rot("Z", 45); f = Piece(); rb = ri + .03\n'),
 ('    for c in (-PAS_B, 0, PAS_B): l = math.sqrt(max((ri + .03) ** 2 - (abs(c) + L_B / 2) ** 2, .01)); f = f + extrusion(rect(2 * l, L_B, 0, 0, c), zr + .05, zr + .10, fin="peinture_blanche")\n',
  '    for c in (-PAS_B, 0, PAS_B): q = [(rb * math.cos(t), rb * math.sin(t)) for t in np.linspace(math.asin((c - L_FIXE / 2) / rb), math.asin((c + L_FIXE / 2) / rb), 4)]; f = f + extrusion(q + [(-u, v) for u, v in q[::-1]], zr + .048, zr + .090, fin="peinture_blanche")      # chaque bande va jusqu\'au tube\n'),
 ('    y = np.arange(-5, 4) * L_B + L_B / 2; m0 = -L_B / 2;', '    y = np.sort(np.r_[[v + s * L_ROUGE / 2 for v in (-2 * PAS_B, -PAS_B, 0, PAS_B) for s in (-1, 1)], .44]); m0 = -L_B / 2;'),
 ('U.append([(q, y[i]), (q, y[i + 1]), (q + .5, y[i + 1]), (q + .5, y[i])]); Mt.append("vert_vif" if vert else "rouge_vif")', 'U.append([(q, y[i] + .1 * i), (q, y[i + 1] + .1 * i), (q + .5, y[i + 1] + .1 * i), (q + .5, y[i] + .1 * i)]); Mt.append("vert_vif" if vert else "rouge_vif")      # un ilot par bande : le rouge ne deborde pas sur le vert'),
 ('f, g, m = voyant(sur_peau(y, a, 0, (0, 0, -1.0)), R_VE, -.062, -.36);', 'f, g, m = voyant(sur_peau(y, a, 0, (0, 0, -1.0)), R_VE, -.062, -.155, rg=R_VE - .012, zg=(-.030, -.008));'),
 ('f, g, m = voyant(M_, R_VI, -.08, -.385, R_VI - .005);', 'f, g, m = voyant(M_, R_VI, -.08, -.30, R_VI - .005);'),
 ('ajoute(q[0], "PC_VOYANTS_EXT", "PORTE_CABINE", "Corps des cinq voyants extérieurs du verrouillage", "[M]", (16, 0, 0));', 'ajoute(q[0], "PC_VOYANTS_EXT", "PORTE_CABINE", "Corps des cinq voyants extérieurs du verrouillage", "[M]", (16, 0, 0), densite=2.0);'),
 ('"[O] [P]", (0, 0, 0), densite=1.3)', '"[O] [P]", (0, 0, 0), densite=3.0)'),
 # --- levier interieur : dessus du cadre en deux ilots, l'un vu, l'autre cache par la garniture
 ('(R_ * math.cos(math.radians(v)), R_ * math.sin(math.radians(v))) for v in np.linspace(225, 360 + f, 9)]', '(R_ * math.cos(math.radians(v)), R_ * math.sin(math.radians(v))) for v in np.r_[217.5, np.linspace(225, 360 + f, 9)]]'),
 ('(lb - .28, haut(lb)), (7.0, haut(7.0))], [0, .42, .5, .5, 0])[1:-1])\n', '(lb - .28, haut(lb)), (7.0, haut(7.0))], [0, .42, .5, .5, 0])[1:-1] + [(lb - 1.47, haut(lb))])\n'),
 ('    return em.T(M_), (bloc(k, .36, .88, .12, "inox_poli", bas=.06) + bloc(g, .60, .915, .035, "cuir_noir")).T(M_)\n',
  '    # dessus du cadre coupe juste sous le bord de la garniture : l\'ombre de la partie cachee ne deborde pas sur le metal vu\n'
  '    c = bloc(k, .36, .88, .12, "inox_poli", bas=.06); vu = [i for i, a in enumerate(c.f) if min(c.v[j][2] for j in a) < .879]; c.f, c.uv, c.m = ([l[i] for i in vu] for l in (c.f, c.uv, c.m)); Q_ = G.rentre(k, .12); pres = lambda x, y: min(range(len(Q_)), key=lambda i: math.dist(Q_[i], (x, y)))\n'
  '    i0, i1 = pres((R - .12) * math.cos(math.radians(217.5)), (R - .12) * math.sin(math.radians(217.5))), pres(lb - 1.47, haut(lb) - .12); co = [(-.1, y0 + .015), (.45, y0 + .08), (.95, y0 + .33), (1.40, xb(1.4) - .10), (2.0, xb(2.0) + .02), (lb - 1.10, xb(lb - 1.10) + .03)]\n'
  '    for P_, dec in ((Q_[i0:i1 + 1] + co[::-1], 6000.0), (Q_[i1:] + Q_[:i0 + 1] + co, 7000.0)): c = c + Piece().ajoute([(x, y, .88) for x, y in P_], [tuple(range(len(P_)))], [[(x + dec, y) for x, y in P_]], "inox_poli")\n'
  '    return em.T(M_), (G.propre(c) + bloc(g, .60, .915, .035, "cuir_noir")).T(M_)\n'),
 ('"[M] [O]", (-17, 0, 0), "C", 1.4)', '"[M] [O]", (-17, 0, 0), "C", 2.2)'),
 # --- garniture basse : grille plus fine, bourrelet sans entailles
 ('"PC_GARNI_BAS", 2380, fin="garniture_noire", pas=.115, vif=.010)', '"PC_GARNI_BAS", 3900, fin="garniture_noire", pas=.085, vif=.010)'),
 # --- moquette du seuil jusqu'au bout de l'echancrure du plancher
 ('((-218.72, -221.7, -227.0, -232.8, -236.4, -239.45), .52)', '((-218.72, -221.7, -227.0, -232.8, -236.4, -240.15), .52)'),
])
