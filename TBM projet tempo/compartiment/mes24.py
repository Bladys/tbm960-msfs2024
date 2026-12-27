import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
    from mes17 import coupe
import numpy as np
np.set_printoptions(precision=2, suppress=True, linewidth=160)
D = lambda im, a, b, X: M.diametre(im, a, b, np.array(X, float))
print("gaine noire annelee, diametre :", "%.2f" % D("865g", (967.6, 691.9), (916.8, 817.5), (13.6, 4.4, 49.5)), "%.2f" % D("865g", (780, 616), (737.5, 721), (12.8, 4.2, 45.8)), " pas des anneaux %.2f" % D("865g", (900, 730), (926.5, 742), (13.5, 4.3, 48.5)))
# languettes roses du joint avant : bouts haut et bas dans le plan du cadre (s ~ 32,3) ; bande brune
for nom, a, b in (("languette 1", (38, 222), (80, 280)), ("languette 2", (125, 182), (147, 240)), ("languette 3", (207, 148), (228, 208)), ("languette 4", (289, 125), (301, 186)), ("languette 5", (365, 108), (373, 170))):
    A, B = coupe("865g", a, 2, 32.6)[0], coupe("865g", b, 2, 33.0)[0]; print(nom, A, B, "longueur %.2f" % D("865g", a, b, A), "largeur %.2f" % D("865g", (a[0] - 4.5, a[1] + 1.5), (a[0] + 4.5, a[1] - 1.5), A))
for a, b in (((40, 222), (50, 270)), ((140, 172), (150, 222)), ((262, 131), (268, 184)), ((383, 101), (386, 150))):
    A, B = coupe("865g", a, 2, 32.6)[0], coupe("865g", b, 2, 32.6)[0]; print("bande brune", A, B, "largeur vue %.2f" % D("865g", a, b, A))
