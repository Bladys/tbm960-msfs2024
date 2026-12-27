# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, __file__.replace("\\", "/").rsplit("ed_", 1)[0])
from edite import edite
edite("pieces_train_trappes.py", [
    # --- pieces couchees sur la porte : elles suivent la peau, pas l'axe
    ("def peint(p, test, fin):\n",
     "_EA = np.arange(45.0, 93.6, .5); _EV = np.array([y_peau(xch(-a) - .3, -a) - axe(1, -a)[0][1] for a in _EA])          # hauteur de la peau par rapport a l'axe de charniere, qui est droit alors que le ventre est bombe : -0,28 in au milieu, +0,38 tout a l'arriere\n"
     "def ecart(a): return float(np.interp(-a, _EA, _EV))\n"
     "\n\n"
     "def pose_peau(p, c, a, ordre=\"UDV\", at=(0, 0, 0), u0=None, u1=None):\n"
     "    \"\"\"Comme pose, pour une piece vissee sur la porte : elle est posee sur la peau et non sur l'axe. Entre u0 et u1 (distances a l'axe) elle passe de l'un a l'autre : les noeuds restent sur l'axe, la lame est a fleur.\"\"\"\n"
     "    q = p.T(cadre(c, a, ordre) @ tra(*at)); U = np.array([xch(z) for z in q.v[:, 2]]) - c * q.v[:, 0]; t = np.ones(len(U)) if u0 is None else np.clip((U - u0) / (u1 - u0), 0, 1); q.v[:, 1] += t * t * (3 - 2 * t) * np.interp(-q.v[:, 2], _EA, _EV); return q.T(ouvre(c))\n"
     "\n\n"
     "def couche(p, c):\n"
     "    \"\"\"Piece decrite en (u, v, a), porte fermee : posee sur la peau, puis ouverte avec la porte.\"\"\"\n"
     "    q = p.T(np.diag([-1.0 if c > 0 else 1.0, 1, 1, 1])); q.v = np.array([pt(c, *w) for w in p.v]); return q.T(ouvre(c))\n"
     "\n\n"
     "def peint(p, test, fin):\n"),
    # --- coin arriere rond, concentrique a celui de l'ouverture du ventre
    ("LEVRE, PEAU, JEU = .14, .100, .012 ",
     "R_COIN = .72                                                                  # coin arriere exterieur, concentrique au coin rond de l'ouverture du ventre (rayon 0,80, cotes_fuselage.R_PUITS) : le joint reste ouvert de 1 a 3 mm tout le long\n"
     "LEVRE, PEAU, JEU = .14, .100, .012 "),
    ("L += g3[:5] + [(-82.66, .935, None, 1, 1)] + g3[5:] + [(A_BOUT + e, .03, A_BOUT + .10 if e == 0 else None, g, 1) for e, g in ((.80, 1), (.74, .9), (.48, .1), (.42, 0), (0, 0))]          # la rampe arriere est raide et courte [V]\n",
     "coin = [(R_COIN * (1 - math.sin(math.radians(t))), .03 + R_COIN * (1 - math.cos(math.radians(t)))) for t in (13, 26, 39, 52, 65, 78)]; uc = lambda e: .03 + R_COIN - math.sqrt(max(R_COIN ** 2 - max(R_COIN - e, 0.0) ** 2, 0.0))\n"
     "    L += g3[:5] + [(-82.66, .935, None, 1, 1)] + g3[5:] + sorted([(A_BOUT + e, uc(e), None, g, 1) for e, g in ((.80, 1), (.74, .9), (.48, .1), (.42, 0), (0, 0))] + [(A_BOUT + e, u, None, 0, 0) for e, u in coin], key=lambda q: -q[0])          # la rampe arriere est raide et courte [V] ; coin rond\n"),
    ("            if k == 1 and i == der: uk = .13                                                               # petit pan coupe au coin arriere\n", ""),
    # --- lames et noeuds
    ("    P = []; A = lambda p, a, ordre=\"UDV\", at=(0, 0, 0): P.append(pose(p, c, a, ordre, at))\n    # avant : la peau noire",
     "    P = []; A = lambda p, a, ordre=\"UDV\", at=(0, 0, 0): P.append(pose_peau(p, c, a, ordre, at, *((.18, .60) if a == A0 else (.17, .36))))\n    # avant : la peau noire"),
    ("        for b0, b1 in partage(l, H_NOEUD[k])[0]: A(peint(extrusion(q, -b1, -b0, fin=BLANC), lambda x, y, z: y < .03 or x < -.06, NOIR), a, \"UVD\")\n",
     "        for b0, b1 in partage(l, H_NOEUD[k])[0]: A(extrusion(q, -b1, -b0, fin=NOIR), a, \"UVD\")          # noeuds noirs tout autour : porte fermee, on les voit de dehors par les jours\n"),
    ("A(peint(extrusion(n, -b1, -b0, fin=BLANC), lambda x, y, z: (x < .04 and x + y < .06) or y < -.12, NOIR), a, \"UVD\")\n",
     "A(extrusion(n, -b1, -b0, fin=NOIR), a, \"UVD\")\n"),
    ("\"acier_nu\" if k == 0 else \"acier_poli\"), a, \"UVD\")\n    return somme(P) + goujon(c)", "\"acier_nu\" if k == 0 else \"acier_phosphate\"), a, \"UVD\")          # axes sombres au milieu et derriere : leurs bouts se voient de dehors dans les crans de la peau\n    return somme(P) + goujon(c)"),
    # --- lattes
    ("LATTES = [(-47.47, CH[1][0] + .15), (CH[1][1] - .12, -73.60), (-73.70, CH[2][0] + .15), (CH[2][1] - .12, A_BOUT + .30)] ", "LATTES = [(-47.47, CH[1][0] + .15), (CH[1][1] - .12, -73.60), (-73.70, CH[2][0] + .15), (CH[2][1] - .12, A_BOUT + .80)] "),
    ("P = []; S_ = lambda um, vm, z, d=0.0: [(x, y, z - d * q) for x, y, q in ((.285, .190, 1)", "P = []; S_ = lambda um, vm, a, d=0.0: [(x, y, a - d * q) for x, y, q in ((.285, .190, 1)"),
    ("        z0, z1 = le_long(c, a0), le_long(c, a1); av = [(.90, .505, 0, 0)] if i == 2", "        av = [(.90, .505, 0, 0)] if i == 2"),
    ("n = max(1, math.ceil((z0 - z1) / 9.0))          # grand arrondi au coin bas de l'avant [P]\n        P.append(pose(voile([S_(u, v, z0 - e, d) for u, v, e, d in av] + [S_(.90, .505, z0 + (z1 - z0) * t / n) for t in range(1, n)] + [S_(u, v, z1 + e) for u, v, e in ar], BLANC), c, A0, \"UVD\"))\n        for a in VIS_LATTE[i]: P.append(pose(vis(.082, .052, 7, BRUNI), c, float(a), at=(.50, 0, .235)))",
     "n = max(1, math.ceil((a0 - a1) / 5.0))          # grand arrondi au coin bas de l'avant [P]\n        P.append(couche(voile([S_(u, v, a0 - e, d) for u, v, e, d in av] + [S_(.90, .505, a0 + (a1 - a0) * t / n) for t in range(1, n)] + [S_(u, v, a1 + e) for u, v, e in ar], BLANC), c))\n        for a in VIS_LATTE[i]: P.append(pose_peau(vis(.082, .052, 7, BRUNI), c, float(a), at=(.50, 0, .235)))"),
    # --- joint
    ("    \"\"\"Joint tubulaire rouge, d'un seul tenant de la charniere avant au bout arriere : pince sous la latte, il se resserre et passe derriere les noeuds des charnieres ; ouvert a l'avant. Le dessous, qu'on verrait de dehors par la fente porte fermee, est noirci.\"\"\"\n",
     "    \"\"\"Joint tubulaire rouge, d'un seul tenant de la charniere avant au bout arriere : pince sous la latte, il se resserre et passe par-dessus les noeuds des charnieres, puis tourne avec le coin rond de la porte ; ouvert a l'avant. Le dessous, qu'on verrait de dehors par la fente porte fermee, est noirci.\"\"\"\n"),
    ("    z = lambda a: le_long(c, a); a0, a1 = -47.33, A_BOUT + .16; q = [R_(.112, z(a0) - .6), R_(.112, z(a0)), D_(z(a0))]\n    for k in (1, 2): q += [D_(z(CH[k][0] + .24)), R_(.120, z(CH[k][0] + .02), .240, .400), R_(.120, z(CH[k][1] - .02), .240, .400), D_(z(CH[k][1] - .22))]\n    q = voile(q + [D_(z(a1))], ROUGE, dec=0.0); z0 = z(a0); peint(q, lambda x, y, z: z0 - .61 < z < z0 - .05 and math.hypot(x - .115, y - .385) < .122, \"caoutchouc_noir\")\n    P.append(pose(noircit(q), c, A0, \"UVD\"))\n",
     "    a0, ac, uc = -47.33, A_BOUT + R_COIN, .03 + R_COIN; q = [R_(.112, a0 - .6), R_(.112, a0), D_(a0)]; suite = lambda b: [D_(q[-1][0][2] + (b - q[-1][0][2]) * t / n) for n in (max(1, math.ceil((q[-1][0][2] - b) / 5.0)),) for t in range(1, n + 1)]\n"
     "    for k in (1, 2): q += suite(CH[k][0] + .34); q += [R_(.120, a, .240, max(.400, .335 - ecart(a))) for a in (CH[k][0] + .02, CH[k][1] - .02)] + [D_(CH[k][1] - .34)]\n"
     "    q += suite(ac); q += [[(uc - (uc - u) * math.cos(t), v, ac - (uc - u) * math.sin(t)) for u, v, _ in D_(0)] for t in np.radians((15, 30, 45, 60, 74))]          # le joint tourne avec le coin de la porte\n"
     "    q = voile(q, ROUGE, dec=0.0); peint(q, lambda x, y, z: a0 - .61 < z < a0 - .05 and math.hypot(x - .115, y - .385) < .122, \"caoutchouc_noir\"); P.append(couche(noircit(q), c))\n"),
    ("        z0, z1 = le_long(c, a0) + (0, -.06, .04, 0)[i], le_long(c, a1) + (.06, -.04, .06, .10)[i]; S_", "        z0, z1 = a0 + (0, -.06, .04, 0)[i], a1 + (.06, -.04, .06, .10)[i]; n = max(2, math.ceil((z0 - z1) / 5.0)); S_"),
    ("S_(.875, z0 - .16), S_(.875, (z0 + z1) / 2), S_(.875, z1 + .24), S_(.82, z1 + .08), S_(.68, z1)], ROUGE, dec=300)), c, A0, \"UVD\"))",
     "S_(.875, z0 - .16)] + [S_(.875, z0 + (z1 - z0) * t / n) for t in range(1, n)] + [S_(.875, z1 + .24), S_(.82, z1 + .08), S_(.68, z1)], ROUGE, dec=300)), c))"),
])
