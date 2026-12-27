import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts22 import *; import pieces_fus_porte_pilote as Q
S0 = np.arange(94., 122.5, .1) % Q.TOUR; q0_, w0_, _ = Q.au(S0); DT = np.array([float(Q.d_tube(s)) for s in S0])
def ligne(e, d): return N3.p330(K.point(q0_ + e * w0_, np.broadcast_to(d, len(S0)).astype(float)))
def a_y(y, L): i = np.abs(L[:, 1] - y).argmin(); return i, L[i]
G = [(584, 616, 400), (593, 626.5, 453.8), (597.7, 628.5, 500), (595.8, 628.5, 550), (592, 625.8, 600), (595.8, 627, 646), (600.8, 632, 684.6), (606, 638, 723), (611, 643.8, 761.5), (615.8, 650.8, 800), (620, 655, 838.5), (623.5, 659, 877), (626.5, 662, 915), (628.5, 664, 954), (628, 667.5, 1055), (633, 670, 1138), (640, 678, 1201), (653, 690, 1255), (661, 693, 1282), (662, 694.6, 1303)]
T_ = {500: 634, 550: 642, 600: 649.6, 646: 656, 684.6: 660, 761.5: 669, 838.5: 676.5, 915: 682, 954: 686}
print("   y : tole photo - modele | joint photo (g, d) milieu | modele milieu a d_tube | largeur photo, largeur modele (tube .30) | d qui met le milieu en place (e -.36)")
L0 = ligne(-.36, DT); LT = ligne(-.07, -.02); LD = {round(dd, 2): ligne(-.36, dd) for dd in np.arange(-2.3, .05, .05)}; LB = [ligne(-.36 + .30 * np.cos(v), DT + .30 * np.sin(v)) for v in np.arange(0, 6.3, .3)]
for g, d, y in G:
    i, m = a_y(y, L0); t = [a_y(y, l)[1][0] for l in LB]; best = min((abs(a_y(y, l)[1][0] - (g + d) / 2), dd) for dd, l in LD.items()); m2 = a_y(y, LT)[1]
    print("%6.1f : %s | %5.1f %5.1f %6.1f | %6.1f (s %.1f, d %.2f) | %4.1f %4.1f | d %.2f" % (y, "%+5.1f" % (T_[y] - m2[0]) if y in T_ else "  -  ", g, d, (g + d) / 2, m[0], S0[i], DT[i], d - g, max(t) - min(t), best[1]))
