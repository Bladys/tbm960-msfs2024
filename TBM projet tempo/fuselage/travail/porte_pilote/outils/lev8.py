import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from lev3 import *; from cam980 import p980, r980
f = lambda P: "(a %.2f y %.2f)" % (P[2], P[1])
def pl(px, x): o, d = r980(np.array(px, float)); d = d[0] if d.ndim > 1 else d; return o + (x - o[0]) / d[0] * d
for x in (22.3, 22.6, 22.9, 23.2, 23.6):
    A, B = pl((369, 598), x), pl((393, 757), x); C, D = pl((375, 583), x), pl((405, 768), x)
    print("x %.1f filet" % x, f(A), f(B), "angle %.1f long %.2f" % (np.degrees(np.arctan2(A[1] - B[1], A[2] - B[2])), np.linalg.norm(A - B)), "| corps haut", f(C), "bas", f(D), "angle %.1f long %.2f" % (np.degrees(np.arctan2(C[1] - D[1], C[2] - D[2])), np.linalg.norm(C - D)), "| pivot", f(pl((374, 752), x)), f(pl((376, 768), x)), "bords droits", f(pl((388, 600), x)), f(pl((410, 745), x)))
print("INT projete", p980(np.array([[22.98, 5.97, -132.40], [23.6, 5.97, -132.4]])).round(0))
