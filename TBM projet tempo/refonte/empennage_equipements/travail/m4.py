import sys; exec(open("m3.py").read().split("ed(F, [")[0].replace("F, G = sys.argv[1:3]", "F, G = sys.argv[1:3]"))
ed(F, [
('"interieur_noir", "soute_gris";', '"interieur_noir", "fuselage_ext";'),
("W_CONGE = _u((-12.4, .30), (-10.7, .40),", "W_CONGE = _u((-12.4, .19), (-10.7, .34),"), ("(10.7, .39), (12.4, .30)) ", "(10.7, .33), (12.4, .19)) "),
("W_LEVRE = _u((-12.4, .42), (-10.7, .66),", "W_LEVRE = _u((-12.4, .27), (-10.7, .54),"), ("(10.7, .44), (12.4, .40)) ", "(10.7, .40), (12.4, .27)) "),
("J_CONE = _u((12.4, .30), (13.4, .245), (15, .21), (24.6, .20), (26.2, .12), (27.1, .03)); J_PLAN = _u((12.4, .42), (13.4, .32), (15, .25), (24.6, .23), (26.2, .13), (27.1, .03))", "J_CONE = _u((12.4, .19), (15, .175), (24.6, .17), (26.2, .11), (27.1, .03)); J_PLAN = _u((12.4, .27), (13.4, .23), (15, .20), (24.6, .19), (26.2, .12), (27.1, .03))"),
("float(th_x(1.10, A_JOINT))", "float(th_x(.98, A_JOINT))"), ("y = np.linspace(26.62, 26.92, 3)", "y = np.linspace(26.36, 26.95, 5)"), ("x = np.linspace(.86, -.86, 3); a = np.full(3, A_JOINT)", "x = np.linspace(.88, -.88, 3); a = np.full(3, A_JOINT)"),
("filet(q, N, .55) for q in (tb.flanc(y, a, 1), tb.haut(x, a), tb.flanc(y[::-1], a, -1))", "filet(q, N, .55) for q in (tb.flanc(y, A_JOINT, 1), tb.haut(x, a), tb.flanc(y[::-1], A_JOINT, -1))"),
("def perditance(p, n, d):", "def perditance(p, n, d, embase=True):"),
("    b = revolution([(.22, 0), (.34, .075),", "    q = q if embase else Piece()\n    b = revolution([(.22, 0), (.34, .075),"),
("nor_plan(95.1, -386.5, 1), (.054, 0, -1))", "nor_plan(95.1, -386.5, 1), (.054, 0, -1), False)"),
('"[M] place, longueur [E] embase", (28, 8, -20)', '"[M] place, longueur ; corps collé à même la tôle", (28, 8, -20)'),
])
ed(G, [('paroi="alu_brosse", fond="alu_brosse"', 'paroi=BL, fond=BL')])
