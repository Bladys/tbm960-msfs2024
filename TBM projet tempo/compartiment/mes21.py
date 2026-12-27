import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from mesure import *
def glisse(im, X, x1):
    """point du rayon de la camera im passant par X (repere du modele), ramene a l'abscisse x1"""
    p = np.array(vraie(np.array(X, float)), float) if False else np.array(X, float)
    # station video de la station modele
    sv = 31.53 + (p[2] - 31.6) / .967; Y = np.array([p[0], p[1], -3.85 - sv]); C = Q[im][3:6]; d = Y - C; t = (x1 - C[0]) / d[0]; Z = C + t * d; return np.round([Z[0], Z[1], SM(-3.85 - Z[2])], 2).tolist()
for n, X, xs in (("cond P1", (13.48, -6.19, 35.05), (13.0, 14.0, 14.5)), ("cond P2", (13.26, -1.01, 40.74), (12.8, 13.8, 14.2)), ("cond P3", (14.41, 1.86, 45.08), (13.6, 14.8)), ("cond P4", (14.78, 6.12, 47.02), (13.6, 14.2)), ("cond P5", (13.92, 7.48, 49.66), (12.4, 13.0)), ("cond P6", (12.26, 8.85, 50.8), (11.4,)), ("cond P7", (10.33, 10.56, 54.33), (9.6,)), ("tresse 2", (16.71, 5.85, 53.75), (15.2, 15.6)), ("tresse 1", (16.06, 9.56, 53.4), (15.6,)), ("annelee 46", (13.04, 4.61, 46.3), (12.9, 13.6)), ("annelee 50", (14.61, 4.43, 50.6), (13.4, 13.8))):
    for x in xs: print("%-10s x -> %.1f : " % (n, x), "  ".join("%s %s" % (im, glisse(im, X, x)) for im in ("906", "874", "877")))
