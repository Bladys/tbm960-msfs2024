L=[
('R_GAINE, ANGLE_FILS = .082, 27.0                   # la gaine monte sur l\'arrière gauche du fût, à 27° derrière la gauche : cachée de face, à côté de l\'étiquette collée derrière le fût',
 'R_GAINE, ANGLE_FILS = .082, ((21.15, 22.30, 23.90, 24.50), (27.0, 27.0, 34.0, 34.0))      # la gaine monte sur l\'arrière gauche du fût : hauteur, angle derrière la gauche. Cachée de face, elle contourne l\'étiquette collée derrière le fût'),
('A = ANGLE_FILS; X = np.array(PASSE_FIL)','A = lambda y: float(np.interp(y, *ANGLE_FILS)); X = np.array(PASSE_FIL)'),
('fut(A, 21.15), fut(A, 22.00), fut(A, 22.90), fut(A, CORDON[0] - .42, .012), fut(A, CORDON[0] - .02, CORDON[2]), fut(A, CORDON[1] + .02, CORDON[2]),\n                v3(1.82, 25.05, -.89), v3(1.98, 25.75, -.76), v3(2.24, 26.38, -.52),',
 '*(fut(A(y), y, e) for y, e in ((21.15, 0), (22.00, 0), (22.90, 0), (CORDON[0] - .42, .012), (CORDON[0] - .02, CORDON[2]), (CORDON[1] + .02, CORDON[2]))),\n                v3(1.70, 25.02, -1.02), v3(1.88, 25.72, -.86), v3(2.20, 26.38, -.56),'),
('a = math.radians(A); u = v3(','a = math.radians(A(y)); u = v3('),
]
