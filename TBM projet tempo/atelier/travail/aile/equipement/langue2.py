import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from langue import *
R = 5.88
for nom, k, L in (("hegm arete haute", "hegm", HAUT), ("hegm contact", "hegm", BAS), ("n694 ext", "n694", N), ("a980 int", "a980", A)):
    o = []
    for p in L:
        q = np.asarray(cyl(k, p, R)).ravel(); P = np.array([178, -4.24, -129.35]) + q[0] * EX + q[1] * EY + q[2] * UR
        o.append("X %.2f Y %.2f a %.2f (h peau %.2f)" % (q[0], q[1], P[2], P[1] - float(np.asarray(G.y_haut(np.array([P[0]]), np.array([P[2]]))).ravel()[0])) if np.isfinite(q).all() else "rien")
    print(nom, " | ".join(o))
