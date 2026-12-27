import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts14 import *
def r3(n, z, px):
    v = rep(z, px); print("%-22s %s %s" % (n, z, px), "-" if v is None else "s %.2f e %.2f d %.2f H %s w %.2f" % (*v[:3], v[3].round(2), REL(v[3][None])[4, 0]))
for n, z, px in (("fente courbe h", "ho", (449, 642)), ("fente courbe m", "ho", (445, 685)), ("fente courbe b", "ho", (428, 729)), ("fente courbe h", "980", (520, 530)), ("fente courbe m", "980", (510, 560)), ("fente courbe b", "980", (493, 587)), ("fente courbe h", "dh", (287.5, 570)), ("fente courbe b", "dh", (281, 612)), ("bouche", "dh", (347, 773)), ("bouche", "ho", (530, 893)), ("bouche", "980", (571, 702)), ("pli creux bas (haut)", "dh", (250, 780)), ("couture chant 1", "dh", (253, 800)), ("couture chant 2", "dh", (268, 900)), ("couture chant 3", "dh", (285, 970))): r3(n, z, px)
# marges autour des fentes : epaisseur de garniture sous le chant
for n, f, s, d in (("AR", f_haut, 56.8, -2.32), ("AR creux", f_haut, 56.8, -2.6), ("HAUT", f_haut, 78.2, -2.30), ("AV", f_haut, 91.9, -2.30), ("BAS", f_bas, 22.4, -1.25)):
    M = Q.sur_porte(f, s, d); z = np.arange(0, 1.7, .1); print(n, "p", M[:3, 3].round(3), "n", M[:3, 2].round(3), "X", M[:3, 0].round(2))
    for x in (-1.0, -.5, 0, .5, 1.0): print("   x %+.1f" % x, " ".join("%+.2f" % v for v in f(M[:3, 3] + x * M[:3, 0] - z[:, None] * M[:3, 2])))
