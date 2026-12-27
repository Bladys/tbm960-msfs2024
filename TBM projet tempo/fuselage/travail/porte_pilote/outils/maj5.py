from rempl import rempl
rempl("40_poignee.py", [
 ('''    S_ = [(-.36, .575, 1.42, .55), (-.475, .60, 1.05, .565), (-.55, .635, .74, .58), (-.63, .685, .48, .60), (-.72, .75, .28, .64), (-.81, .82, .14, .72), (-.90, .87, .05, .83), (zm - .13, .88, .02, .86)]
    p = p + coque(np.array([np.c_[olive(0, a, x, c, 13), np.full(26, z)] for z, a, x, c in S_]), "plastique_noir")''',
  '''    S_ = [(-.36, .575, 1.95), (-.475, .60, 1.62), (-.55, .635, 1.34), (-.63, .685, 1.12), (-.72, .75, .98), (-.81, .82, .91), (-.90, .87, .885), (zm - .13, .88, .88)]; t = np.arange(28) * 2 * math.pi / 28          # socle : (z, rayon, avancee sous la lame)
    p = p + coque(np.array([np.stack([np.where(np.cos(t) > 0, xf, R_) * np.cos(t), R_ * np.sin(t), np.full(28, z)], 1) for z, R_, xf in S_]), "plastique_noir")''')])
