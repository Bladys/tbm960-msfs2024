from rempl import rempl
# ---------------------------------------------------------------- coffre
rempl("pieces_fus_coffre.py", [
 # cable de parc : trace serre dans les courbes, lache dans les parties droites ; section ronde
 ('(32.5, -52.7, -55.4), (40.0, -52.7, -51.4), (51.0, -52.7, -48.2), (63.0, -52.7, -45.5)], 3.6))',
  '(32.5, -52.7, -55.4), (40.0, -52.7, -51.4), (51.0, -52.7, -48.2), (63.0, -52.7, -45.5)], .25)); P = trace(P, 5.0, 2.6)'),
 ('q = balaye(P + .285 * s, .275, 7, "silicone_orange") + balaye(P - .285 * s, .275, 7, "silicone_orange")',
  'q = balaye(P + .285 * s, .275, 14, "silicone_orange") + balaye(P - .285 * s, .275, 14, "silicone_orange")'),
 ('q += extrusion(ovale(1.20, .64, 12), -.13, .13, fin="noir_mat").T(repere(P[i], u[i], s[i]))',
  'q += bloc(ovale(1.20, .64, 20), -.13, .13, .03, "noir_mat", bas=.03).T(repere(P[i], u[i], s[i]))'),
 ('def cable_parc():\n',
  'def trace(P, angle, lmax):\n    """allege une courbe finement echantillonnee : un point tous les angle degres de virage, ou tous les lmax pouces dans les parties droites."""\n    d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); d = d / l[:, None]; g = [0]; a = s = 0.0\n    for i in range(1, len(P) - 1):\n        a += math.degrees(math.acos(float(np.clip(d[i - 1] @ d[i], -1, 1)))); s += l[i - 1]\n        if a >= angle or s >= lmax: g.append(i); a = s = 0.0\n    return P[g + [len(P) - 1]]\n\n\ndef cable_parc():\n'),
])
