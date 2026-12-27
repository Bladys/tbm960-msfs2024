exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/ed2.py", encoding="utf-8").read().split("\ned(")[0])
ed("pieces_fus_escalier.py", ("import mouv_fus_escalier as K\n", "import mouv_fus_escalier as K\nimport mouv_fus_porte_cabine as MPC      # coupe de la tole de seuil, ou se posent les charnieres\n"))
ed("pieces_fus_karman.py",
 ("y0 = np.interp(a, [-236.7, -195.75], [-17.7, -17.0]) - .42; y0 = y0 +", "y0 = Y_BAS_PORTE(a) - .42; y0 = y0 +"),
 ("y1 = np.interp(a, [-229.3, -226, -220.0, -213, -206, -199.0], [-18.45, -18.5, -18.68, -18.85, -18.82, -18.66]);", "y1 = np.interp(a, [-229.3, -226, -220.0, -213, -206, -199.0], [-20.15, -20.12, -20.05, -19.95, -19.72, -19.32]);"),
 ("Y_BAS_PORTE = lambda a: np.interp(a, [-236.7, -195.75], [-17.7, -17.0])                                          # bord bas de la porte de cabine\n",
  "Y_BAS_PORTE = lambda a: np.interp(a, [-239.3, -236.4, -232.8, -227.0, -221.7, -215.0, -207.7, -201.0, -195.75], [-19.80, -19.88, -19.92, -19.87, -19.73, -19.46, -19.10, -18.73, -18.42])      # bord bas de la porte de cabine, releve sur son contour (F._CABINE)\n"),
 ("[-17.95, -18.05, -18.28, -18.5, -18.5, -18.38])], 1)      # arete basse de la bande sous la porte (portes ouvertes de F-HAHF et N960DH) [M]", "[-19.72, -19.78, -19.72, -19.58, -19.33, -18.92])], 1)      # arete basse de la bande sous la porte : x lu sur F-HAHF et N960DH, portes ouvertes [M] ; hauteur descendue avec le bord bas de la porte [D]"),
)
