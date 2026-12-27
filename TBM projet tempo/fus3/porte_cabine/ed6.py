exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/ed2.py", encoding="utf-8").read().split("\ned(")[0])
ed("pieces_fus_karman.py",
 ("(-218.3, 2.02), (-221, 1.86), (-223.5, 1.68), (-225.3, 1.56), (-227, 1.49), (-228.5, 1.44), (-230, 1.40), (-231.1, 1.38), (-231.17, 1.38), (-231.23, 2.0))      # largeur du retour du coin sous le pli, mesuree depuis le milieu de l'arrondi sur F-HAHF, porte ouverte : bande presque constante jusqu'a la pointe (ref/levre_bout.py) [M] ; elle ne rejoint la peau que sur le dernier pouce [E]",
  "(-218.3, 2.02), (-221, 1.86), (-222.2, 1.82), (-223.2, 2.0), (-224.2, 2.45), (-225.2, 3.1), (-226.2, 3.9), (-226.8, 4.6), (-231.23, 4.6))      # largeur du retour du coin sous le pli, mesuree depuis le milieu de l'arrondi sur F-HAHF, porte ouverte, jusque vers a -222 (ref/levre_bout.py) [M] ; derriere, le bas de la porte descend sous le pli : aucune piece fixe ne peut plus passer entre la porte et le coin, qui rejoint donc la peau [D]"),
 ("A_FIN_FIXE = -231.1                                # bout de la languette fixe sous le coin [E]", "A_FIN_FIXE = -226.1                                # bout de la languette fixe sous le coin [D]"),
 ("u = np.clip((-224.0 - a) / (-224.0 - A_FIN_FIXE), 0, 1); w = u * u * (3 - 2 * u); y0 = Y_BAS_PORTE(a) - .42; y0 = y0 + w * (W3[:, 1] + .34 - y0);", "u = np.clip((-222.2 - a) / (-222.2 - A_FIN_FIXE), 0, 1); w = u * u * (3 - 2 * u); y0 = Y_BAS_PORTE(a) - .42; y0 = y0 + w * (np.minimum(W3[:, 1] + .24, y0 + .06) - y0);"),
 ("-218.1, -219.5, -220.7, -221.8, -223.8, -225.5, -226.8, -228.0, -229.0, -229.8, -230.5, A_FIN_FIXE]); K0, W1, W3, s3 = section_mur(a4)", "-218.1, -219.7, -221.0, -222.2, -223.2, -224.2, -225.2, A_FIN_FIXE]); K0, W1, W3, s3 = section_mur(a4)"),
 ("np.interp(a4, [A_FIN_FIXE, -229, -225.5], [.03, .05, .3])", "np.interp(a4, [A_FIN_FIXE, -225.2, -222.2], [.03, .05, .3])"),
 ("A3 = np.array([-206.0, -208, -211, -214, -217, -219.7, -222, -224, -225.5, *BOUT_COIN])", "A3 = np.array([-206.0, -208, -211, -214, -217, -219.7, -221.0, -222.2, -223.2, -224.2, -225.2, -226.1, *BOUT_COIN])"),
 ("A2 = np.array([A_NERV2 - .06, -223.5, -225.5, -227.2, -228.8, -230.0, -230.95])", "A2 = np.array([A_NERV2 - .06, -222.2, -223.2, -224.2, -225.0, -225.6])"),
 ("a = np.array([-201.2, -207.0, -213.5, -220.1, -222.6, -224.9]); K0, W1, W3, _ = section_mur(a)", "a = np.array([-201.2, -207.0, -213.0, -218.5, -221.6]); K0, W1, W3, _ = section_mur(a)"),
)
ed("pieces_fus_porte_cabine.py",
 ('''def rivets_baguette():
''', '''def gousset():
    """petit coin de tole du toit, entre l'arrondi avant de l'ouverture et la bande ronde : sans lui on verrait un trou devant la charniere."""
    t, X = _t_axe(C); g = np.nonzero((X[:, 1] > 27) & (X[:, 2] > EN0 - .3) & (t < EC(X[:, 2]) - .075) & (t > -.60))[0]; q = C[g] + .012 * W[g]; q = q[np.argsort(-q[:, 1])]; a = np.linspace(float(q[0, 1]) - .10, EN0 - .02, 8); return T.tole("PC_GOUSSET", K, np.concatenate([_carte_axe(a, EC(a) - .075)[::-1], q]), d0=-.09, d1=-.002, maille=(.5, .8), bord=(.3, .8), biseau=.02, fin_dos="peinture_noire")


def rivets_baguette():
'''),
 ('''    ajoute(rivets_baguette(), "PC_BAGUETTE_VIS",''', '''    ajoute(gousset(), "PC_GOUSSET", "FUSELAGE", "Coin de tôle du toit, entre l'arrondi avant de l'ouverture et la charnière", "[P] [D]", (0, 5, 0), niv=1)
    ajoute(rivets_baguette(), "PC_BAGUETTE_VIS",'''),
)
