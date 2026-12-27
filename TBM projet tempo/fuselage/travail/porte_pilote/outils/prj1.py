from pts25 import *
for n, P in (("bouton", (23.5, 6.11, -124.83)), ("levier axe", (22.85, 5.93, -132.72)), ("hold haut", (23.66, 6.13 + 1.66, -124.8)), ("tache", None)):
    if P is None: continue
    print(n, "t980", p980(np.array([P])).round(1).tolist() if 'p980' in globals() else None, "n330", (N3.p330(np.array([P])).round(1).tolist() if 'N3' in globals() else None))
