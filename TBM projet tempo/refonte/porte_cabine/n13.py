# -*- coding: utf-8 -*-
"""Sommets et facettes : charniere, plaques des voyants, sangle du renfoncement, logement du crochet 1 noir.  python n13.py <pieces_fus_porte_cabine.py>"""
import sys, os
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("[(sg * .37, hf), (sg * .37, hf - .09), (sg * .22, min(hf - .11, -r * .62))]", "[(sg * .37, hf - .03), (sg * .22, min(hf - .11, -r * .62))]")
r("V += [(m0 - l, v, zr), (m0 + l, v, zr), (m0 + l, v, zr + .03), (m0 - l, v, zr + .03)]", "V += [(m0, v, zr), (m0 + l, v, zr + .03), (m0 - l, v, zr + .03)]          # section en triangle : seul le dessus se voit")
r("for q in range(4): k = (q + 1) % 4; Fa.append((4 * i + q, 4 * i + 4 + q, 4 * i + 4 + k, 4 * i + k))", "for q in range(3): k = (q + 1) % 3; Fa.append((3 * i + q, 3 * i + 3 + q, 3 * i + 3 + k, 3 * i + k))")
r("n = 4 * len(y); Fa += [(0, 1, 2, 3), (n - 1, n - 2, n - 3, n - 4)]; U += [[(0, 0), (1, 0), (1, .1), (0, .1)]] * 2", "n = 3 * len(y); Fa += [(0, 1, 2), (n - 1, n - 2, n - 3)]; U += [[(0, 0), (1, 0), (1, .1)]] * 2")
r("f = np.array(G.souple([(y, a, 0) for y, a in Q], .95))[:, :2]", "f = np.array(G.souple([(y, a, 0) for y, a in Q], .55))[:, :2]")
r('4900, soude=37.0, fin=FIN_BAS, pas=.08, vif=.012)', '4900, soude=37.0, fin=FIN_BAS, pas=.08, vif=.012, zones=[(lambda P: u_bande(*P.T) - 2.93, "interieur_noir")])      # derriere le crochet 1, sous le filet clair, le moulage est noir comme la bande')
compile(t, f, "exec"); open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f); print("fait")
