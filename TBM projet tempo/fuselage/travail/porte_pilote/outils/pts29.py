import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
CB = [(0, 875), (50, 895), (75, 902), (110, 905), (140, 902), (175, 895), (225, 885), (275, 874), (325, 861), (375, 849), (420, 835), (440, 826)]
for p in ((500, 760), (508, 758.5), (518, 759), (526, 761.5), (534, 765), (541, 769), (548, 772), (557, 774), (566, 774), (578, 770), (584, 766), (590, 762), (598, 757), (606, 752)): courbe("couture t980 %s" % (p,), p, CB)
print("rayons de l'arete superieure (bord haut de la bande claire n330) avec x 20.8 / 21.2")
for x in (20.6, 21.2, 22.0): print("x", x, " ".join("(%.2f, %.2f)" % tuple(plan(p, x)[[2, 1]]) for p in ((40, 855), (75, 862), (120, 872), (150, 870), (155, 867), (200, 852), (250, 840), (300, 837), (350, 830), (375, 815), (400, 790))))
