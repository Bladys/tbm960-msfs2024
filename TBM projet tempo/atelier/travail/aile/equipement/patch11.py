import os
FD = os.environ["FDW"]
f = FD + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
rempl("""        o, n = _sur(PLAQ[0], PLAQ[1] + da * .495, "h"); L.append(dict(nom="eq_placard_carburant_%d" % k, sur="EQ_PLACARD", o=tuple(np.array(o) + .009 * np.array(n)), n=n, x=(1, 0, 0),""",
"""        q = Decale(*PLAQ[:2], "h")([(da * .495, -1), (da * .495, 0), (da * .495, 1)]); t = PEAU.point(q); n = tuple(map(float, PEAU.normale(q)[1])); t = t[2] - t[0]; t = t * np.sign(t[0]); L.append(dict(nom="eq_placard_carburant_%d" % k, sur="EQ_PLACARD", o=tuple(map(float, PEAU.point(q[1:2], .009)[0])), n=n, x=tuple(map(float, norme(t))),""")
open(f, "w", encoding="utf8").write(s)
