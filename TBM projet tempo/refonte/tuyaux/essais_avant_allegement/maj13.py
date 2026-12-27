p = "refonte/tuyaux/essais/neuf2.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
r("def ferrures_vertes():", '''def _platine_avant():
    """Repere de la platine verte du coin avant bas : x vers la peau, y vers le bas, z vers l'arriere."""
    return repere(V(20.59, -3.0, 32.0), (.24, -.01, -.97), (.97, -.05, .24))


def ferrures_vertes():''')
r("Y = repere(V(20.59, -3.0, 32.0), (.24, -.01, -.97), (.97, -.05, .24)); c = adouci(", "Y = _platine_avant(); c = adouci(")
r('    p = p + bloc(rect(.92, 1.86, .455, -.98, -.03)', '''    # patte qui porte le bout avant de la gaine a fil blanc, boulonnee au bas de la platine [E]
    p = p + bloc(adouci([(-5.55, 2.80), (-2.65, 2.80), (-3.0, 4.3), (-3.25, 5.75), (-4.95, 5.75), (-5.2, 4.3)], [.12, .12, .4, .45, .45, .4]), .10, .19, .02, f, bas=.0, trous=[[(-4.1 + .36 * math.cos(t), 4.95 + .36 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]][::-1]]).T(Y) + aux(_ecrou_f(.14), [(-5.15, 3.05), (-4.1, 3.05), (-3.05, 3.05)], .19).T(Y)
    p = p + bloc(rect(.92, 1.86, .455, -.98, -.03)''')
open(p, "w", encoding="utf-8", newline="\n").write(s)
p = "refonte/tuyaux/essais/neuf3.py"; s = open(p, encoding="utf-8").read()
r("C = [V(16.55, -7.75, 34.0), V(16.62, -7.80, 36.0), V(16.8, -7.72, 38.5)", "Y = _platine_avant(); C = [_l(Y, -4.1, 4.95, .22), _l(Y, -4.1, 4.95, 1.2), V(16.85, -7.85, 36.6), V(16.9, -7.74, 38.8)")
r("+ _collier_vis(*au_long(X, .55), .335, .26, (1, .3, 0))", "+ _embase(_l(Y, -4.1, 4.95, .22), _d(Y, 0, 0, 1), .30, \"alu_brut\") + _collier_vis(*au_long(X, .45), .335, .26, (1, .3, 0))")
open(p, "w", encoding="utf-8", newline="\n").write(s)
