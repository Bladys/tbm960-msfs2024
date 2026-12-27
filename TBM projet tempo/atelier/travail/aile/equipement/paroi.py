import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from langue import *
O2 = np.array([178, -4.26, -129.35]); RC = 5.90
def h(X, a):      # hauteur du cylindre au-dessus de la peau, au point local X, station a
    Y = np.sqrt(RC ** 2 - X ** 2); z = (a - O2[2] - 0) / UR[2] - 0; P = O2 + X * EX + Y * EY + z * UR; P = P + (a - P[2]) / UR[2] * UR; return P[1] - float(np.asarray(G.y_haut(np.array([P[0]]), np.array([P[2]]))).ravel()[0])
for X, a in [(3.70, -135.4), (3.15, -136.3), (2.65, -137.3), (2.2, -138.4), (1.8, -139.7), (1.5, -141.0), (1.28, -142.3), (1.12, -143.1), (.8, -143.42), (0, -143.46)]:
    n = [q for q in np.linspace(0, 5.8, 581) if h(q, a) > .12]; m = [q for q in np.linspace(0, 5.8, 581) if h(-q, a) > .12]
    print("a %.2f  X %.2f : hauteur du cylindre ext %.2f int %.2f crete %.2f ; largeur ou h>.12 : ext %.2f int %.2f" % (a, X, h(X, a), h(-X, a), h(0, a), max(n, default=0), max(m, default=0)))
P = peau("hegm", (3558, 1390), DEC["hegm"]); print("vis de peau s %.2f a %.2f y %.2f" % (P[0] - 178, P[2], P[1])); P = peau("hegm", (3558, 1390), 0 * DEC["hegm"]); print("  camera d'origine s %.2f a %.2f" % (P[0] - 178, P[2]))
print("boudin H a 182.7", G.BOUDIN_H(182.7), "retrait", G.RETRAIT_VIS_BOUDIN)
