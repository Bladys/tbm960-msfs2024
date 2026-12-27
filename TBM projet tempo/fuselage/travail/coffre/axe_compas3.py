# compas : bas impose par la cloison et la doublure, haut ajuste ; ecarts restants le long de la partie visible
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("axe_compas2.py", encoding="utf-8").read())
import surface_fuselage as S
def peau_x(y, a, d): Pp = S.point(np.radians(np.linspace(40, 122, 120)), np.full(120, float(a)), d); o = np.argsort(Pp[:, 1]); return float(np.interp(y, Pp[o, 1], Pp[o, 0]))
print("doublure (d -1.045) x a y =", {y: round(peau_x(y, -76.4 if y < 0 else -78.7, -1.045), 2) for y in (-5, -4, -3.7, -2, 0, 2, 4, 5, 5.5, 6)})
def essai(Q, V=None, haut=1.0):
    Q = np.array(Q, float)
    def r(o): return np.r_[dist(A, o, Q, D), dist(B, o, Q, Yc) * .7, (A.proj(o)[0] - [875.3, 167]) * haut]
    O = F.applique(P, np.array(V)) if V is not None else least_squares(r, [28.3, 8.2, -78.7]).x; V = F.applique(np.linalg.inv(P), O)
    print("bas %s haut ouvert %s ferme %s (bord - %.2f) | LVYd %s | LVY1 %s | tete LVYd %s | L %.2f -> %.2f" % (np.round(Q, 2), np.round(O, 2), np.round(V, 2), K.bord(V[1]) - V[2], np.round(dist(A, O, Q, D)[::3], 1).tolist(), np.round(dist(B, O, Q, Yc)[[0, 2, 4, 7, 11]], 1).tolist(), np.round(A.proj(O)[0], 1), np.linalg.norm(V - Q), np.linalg.norm(O - Q)))
for Q in ((24.35, -3.75, -76.36), (24.0, -3.9, -76.36), (23.7, -3.9, -76.36), (24.35, -4.2, -76.36), (24.35, -5.0, -76.36)):
    for h in (.4, 2.0): essai(Q, None, h)
essai((23.55, -4.0, -76.41), K.VERIN_PORTE)
