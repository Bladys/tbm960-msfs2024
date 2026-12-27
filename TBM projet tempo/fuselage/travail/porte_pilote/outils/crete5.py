"""crete du pan oblique : silhouettes de quatre photos (t980, F-HAHF, N960DH) -> droites dans le plan (e, d) a s donne"""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; import commun as CO
A_, B_, _ = F.AXES["PORTE_PILOTE"]; cam = {"980": p980}
for z_, an in (("ho", -117.25), ("dh", -119.75)): cam[z_] = (lambda z_, M: lambda P: CO.projz(z_, F.applique(M, P)))(z_, F.matrice(A_, B_, an))
def bande(z_, s, x):
    q, w, _ = au(np.array([s])); f = cam[z_]; P0, P1 = f(K.point(q, 0.0))[0], f(K.point(q, -1.0))[0]; return P0 + x * (P1 - P0)
z8 = lambda x, y: np.array((260 + x / 2.6, 20 + y / 2.6))
SIL = {"980": np.array([z8(*p) for p in ((525, 452), (540, 500), (575, 590), (598, 640), (625, 708), (658, 785), (692, 855), (733, 945), (760, 1015), (785, 1085), (805, 1160), (818, 1235), (822, 1290))]),
       "ho": np.array([bande("ho", s, x) for s, x in ((78, 2.95), (80, 2.82), (82, 2.70), (84, 2.60), (86, 2.52), (88, 2.46), (90, 2.44), (92, 2.42), (93.5, 2.42))]),
       "dh": np.array([bande("dh", s, x) for s, x in ((78, 3.10), (80, 3.03), (82, 3.02), (84, 3.0), (86, 2.99), (88, 2.98), (89.5, 2.96))])}
def ecart(z_, s, e, d):
    """distance signee (px) du point (s, e, d) a la silhouette, positive au dela, et echelle"""
    q, w, _ = au(np.array([s])); f = cam[z_]; p = f(K.point(q + e * w, d))[0]; L = SIL[z_]; i = np.linalg.norm(L - p, axis=1).argmin(); a, b = L[max(i - 1, 0)], L[min(i + 1, len(L) - 1)]; t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]]); g = f(K.point(q + (e - .5) * w, d))[0] - p
    if g @ n > 0: n = -n
    return (p - a) @ n
if __name__ == "__main__":
    for s in (79, 81, 83, 85, 87, 89, 90.5):
        print("s", s, end="  ")
        for z_ in cam:
            c0, ce, cd = ecart(z_, s, -.4, -3.5), ecart(z_, s, .1, -3.5) - ecart(z_, s, -.4, -3.5), ecart(z_, s, -.4, -4.0) - ecart(z_, s, -.4, -3.5); ce, cd = ce / .5, cd / .5; print("%s: ecart %.1f px a (-.4,-3.5) ; par pouce de e %.1f, de profondeur %.1f ; d pour e -.2/-.5/-.8/-1.1 : %s |" % (z_, c0, ce, cd, " ".join("%.2f" % (-3.5 + (c0 + ce * (e + .4)) / cd) for e in (-.2, -.5, -.8, -1.1))), end=" ")
        print()
