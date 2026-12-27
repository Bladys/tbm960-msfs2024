import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
    from mes17 import coupe
import numpy as np
np.set_printoptions(precision=2, suppress=True, linewidth=160)
# arceau : bords haut et bas du tube, image 865g (agrandissement)
for s in (35.66, 36.5, 34.8):
    print("plan s", s)
    for nom, a, b in (("lien 1", (668, 92), (676, 168)), ("milieu", (760, 100), (770, 170)), ("lien 2", (828, 116), (836, 172)), ("gauche", (560, 118), (610, 172)), ("bas", (395, 308), (470, 322))):
        A, B = coupe("865g", a, 2, s)[0], coupe("865g", b, 2, s)[0]; m = coupe("865g", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 2, s)[0]
        print("  %-7s milieu" % nom, m, "rayon %.2f" % np.hypot(m[0], m[1]), "angle %.1f" % np.degrees(np.arctan2(m[1], m[0])), "diametre %.2f" % M.diametre("865g", a, b, m))
