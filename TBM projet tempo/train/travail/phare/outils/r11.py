L=[
('R_GAINE, ANGLE_FILS = .082, 34.0                   # la gaine monte sur l\'arrière gauche du fût, à 34° derrière la gauche',
 'R_GAINE, ANGLE_FILS = .082, 27.0                   # la gaine monte sur l\'arrière gauche du fût, à 27° derrière la gauche : cachée de face, à côté de l\'étiquette collée derrière le fût\n'
 'CORDON = (23.99, 24.42, .14)                       # cordon de mastic crème du module corps, que la gaine enjambe : bas, haut, épaisseur'),
('r0 = K.R_CORPS + R_GAINE + .012; A = ANGLE_FILS; yb = K.Y_BAGUES[0]; X = np.array(PASSE_FIL)','r0 = K.R_CORPS + R_GAINE + .012; A = ANGLE_FILS; X = np.array(PASSE_FIL)'),
('fut(22, 20.20, .06), fut(30, 20.62), fut(A, 21.15), fut(A, 22.00), fut(A, 22.90), fut(A, yb - .45, .03), fut(A, yb, .075), fut(A, yb + .45, .04),\n                v3(1.70, 25.05, -1.06), v3(1.92, 25.75, -.86), v3(2.22, 26.38, -.56),',
 'fut(18, 20.20, .06), fut(24, 20.62), fut(A, 21.15), fut(A, 22.00), fut(A, 22.90), fut(A, CORDON[0] - .42, .012), fut(A, CORDON[0] - .02, CORDON[2]), fut(A, CORDON[1] + .02, CORDON[2]),\n                v3(1.86, 25.05, -.90), v3(1.99, 25.75, -.76), v3(2.24, 26.38, -.52),'),
('pont(21.35, .10, .028, "gaine_noire", True) + pont(22.75, .10, .028, "gaine_noire", True) + pont(yb, .34, .045, "teflon", False, .075)                             # la bague crème du haut, par-dessus la gaine',
 'pont(21.35, .10, .028, "gaine_noire") + pont(23.15, .10, .028, "gaine_noire")'),
('    def pont(y, l, e, fin, embase, dh=0.0):         # frette qui passe par-dessus la gaine, avec ou sans embase collée','    def pont(y, l, e, fin):                         # frette qui passe par-dessus la gaine, sur son embase collée au fût'),
('h = 2 * R_GAINE + .022 + dh; q = bloc(rect(.42, .46, .05, pas=45), -.030, .010, .008, "teflon") if embase else Piece()','h = 2 * R_GAINE + .022; q = bloc(rect(.42, .46, .05, pas=45), -.030, .010, .008, "teflon")'),
]
