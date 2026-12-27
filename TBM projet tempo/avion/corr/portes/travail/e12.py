from rempl import rempl
rempl("mouv_fus_porte_cabine.py", [
 ('LEV_INT = dict(p=(22.7371, 10.5500, -219.1000), x=(0.04674, 0.01819, 0.99874), n=(0.99587, 0.07708, -0.04801))', 'LEV_INT = dict(p=(22.7301, 10.6400, -219.1000), x=(0.04673, 0.01818, 0.99874), n=(0.99576, 0.07853, -0.04802))'),
])
rempl("pieces_fus_porte_cabine.py", [
 ('f, g, m = voyant(M_, R_VI, -.08, -.30, R_VI - .005);', 'f, g, m = voyant(M_, R_VI, -.08, -.385, R_VI - .005);'),
])
