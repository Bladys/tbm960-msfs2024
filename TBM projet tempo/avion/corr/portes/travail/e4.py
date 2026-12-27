from rempl import rempl
rempl("pieces_fus_porte_pilote.py", [
 ('op = [((.415, .235), .345), ((.735, .62), .335), ((.235, .70), .325)]; di = []', 'op = [((.417, .25), .34), ((.735, .593), .32), ((.265, .713), .32)]; di = []'),
 ('for fx, fy in ((.80, .28), (.10, .30), (.45, .865)): p = p', 'for fx, fy in ((.80, .28), (.09, .33), (.53, .90)): p = p'),
 ('return pas_s(a, b, pas=1.3, tol=.012, fin=.55, plus=[c + e * v for c in S_RECEPT for e in (-1, 1) for v in g])', 'return pas_s(a, b, pas=1.9, tol=.014, fin=.55, plus=[c + e * v for c in S_RECEPT for e in (-1, 1) for v in g] + list(np.arange(54.8, 67.0, .61)))'),
])
