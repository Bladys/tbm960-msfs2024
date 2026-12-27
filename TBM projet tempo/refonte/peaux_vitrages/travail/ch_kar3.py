# troisieme passe du karman : bord interieur du dessous sans facettes, nez plus fin
L = []
def r(a, b): L.append((a, b))
r('''    A_ = [-134.0, -135, -136, -137, -138, -139, -140, -141.1, -142.2, -143.6, -145, -146.7, -148.5, -152, -156, -160, -164, -168.5]; R = np.interp(-np.array(A_), [134, 136, 138, 140, 142.2, 145, 148.5, 152, 156, 160, 164, 168.5], [0, .02, .04, .07, .1, .15, .2, .28, .38, .5, .65, .82])''',
  '''    A_ = [-133.6, -134.3, -135, -136, -137, -138, -139, -140, -141.1, -142.2, -143.6, -145, -146.7, -148.5, -150.4, -152.4, -154.4, -156.4, -158.3, -160.2, -162.1, -164.2, -166.5, -169, -172]; R = np.interp(-np.array(A_), [134, 136, 138, 140, 142.2, 145, 148.5, 152, 156, 160, 164, 168.5, 175.4], [0, .02, .04, .07, .1, .15, .2, .28, .38, .5, .65, .82, 1.0])''')
r('''    n = 20; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128, T1 + 134.5, 66); th = stations(A_JOINT1 + CREUX, T1 + 128, 54); sh = noeuds(th, n, angle=5.0)''',
  '''    n = 24; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128, T1 + 134.5, 66); th = stations(A_JOINT1 + CREUX, T1 + 128, 66, angle=6.0); sh = noeuds(th, n, angle=5.0)''')
r('''    """panneau du dessous, du joint du nez au joint en zigzag."""''', '''    """panneau du dessous, du joint du nez au joint en zigzag. Rangs de 2 po au milieu : le bord interieur, courbe, se voit de dessous."""''')
