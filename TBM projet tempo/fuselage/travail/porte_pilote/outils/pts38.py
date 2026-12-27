import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
import dessins_fus_porte_pilote as DE
print("p980 a -126.5, -123.2 (y 6)", p980(np.array([[23.6, 6, -126.5], [23.6, 6, -123.2], [23.6, 7, -124.8], [22.6, 6, -124.8]])).round(1).tolist())
print("p330", p330(np.array([[23.6, 6, -126.5], [23.6, 6, -123.2], [23.6, 7, -124.8], [22.6, 6, -124.8]])).round(1).tolist())
# croisements : bouts des arcs vus par les deux photos
for n, a, b in (("HOLD bout gauche milieu", (463.5, 708), (110, 776)), ("HOLD bout droit milieu", (496, 710), (232, 771)), ("HOLD sommet ext", (478, 669), (172, 691)), ("PULL bout ext", (467, 670), (120, 705)), ("PULL bout int", (459, 678), (97, 722)), ("HOLD ext droit", (501, 709), (247, 768)), ("HOLD ext gauche", (457, 705), (98, 770)), ("bouton (creux)", None, (172, 768))):
    if a is not None: montre(n, _980=a, _330=b)
