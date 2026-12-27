# objet range debout contre la paroi arriere, vu dans LVYd et LVY1 : position et cotes
from camera import *
A, B = charge("LVYd_j"), charge("LVY1_j")
def croise(p, q):
    d1, d2 = A.rayon(np.array([p], float))[0], B.rayon(np.array([q], float))[0]; M = np.stack([d1, -d2], 1); t = np.linalg.lstsq(M, B.pos - A.pos, rcond=None)[0]; X, Y = A.pos + t[0] * d1, B.pos + t[1] * d2; return (X + Y) / 2, float(np.linalg.norm(X - Y))
for nom, p, q in (("haut de la pointe", (952.5, 330.5), (932.0, 155)), ("bas de la pointe", (952.5, 338), (929.5, 177))): X, e = croise(p, q); print(nom, np.round(X, 2), "ecart %.2f" % e, "distance LVY1 %.1f" % np.linalg.norm(X - B.pos))
# axe dans LVY1 : points du milieu, supposes a a constant -89.1 puis -89.6
for a in (-88.9, -89.2, -89.6):
    print("plan a", a)
    for nom, q in (("pointe haut", (932, 155)), ("pointe bas", (929.5, 177)), ("tube haut", (930.5, 180)), ("tube milieu", (929, 210)), ("tube bas", (927, 237)), ("bouton rouge", (926, 254)), ("rouge bas", (925, 267)), ("poignee", (926, 290)), ("poignee bas", (925, 328)), ("tube rouge du fond haut", (911, 165)), ("tube rouge du fond", (911, 200)), ("tube rouge du fond bas", (908, 280))): X = B.sur_plan(np.array([q], float), 2, a)[0]; print("   %-24s %s" % (nom, np.round(X, 2)))
g = lambda P: np.round(B.proj(np.array(P, float)), 1).tolist()
print("mon verrou (x -2.6, a -89.35) : y -7.7, 0, 5.7 ->", g([(-2.6, -7.7, -89.35), (-2.6, 0, -89.35), (-2.6, 5.7, -89.35)]), "LVYd", np.round(A.proj(np.array([(-2.6, 0, -89.35), (-2.6, 5.7, -89.35)])), 1).tolist())
for x in (2, -6, -10, -14, -18): print("tube vertical a x", x, "a -89.35 ->", g([(x, 0, -89.35), (x, 5, -89.35)]))
for a in (-87, -88, -90): print("tube vertical x -2.6 a", a, "->", g([(-2.6, 0, a), (-2.6, 5, a)]))
r = B.rayon(np.array([(921.5, 210), (937.5, 210)], float)); print("largeur angulaire du tube %.4f rad -> a 48.5 in : %.2f in" % (np.arccos(np.clip(r[0] @ r[1], -1, 1)), 48.5 * np.arccos(np.clip(r[0] @ r[1], -1, 1))))
print("---- tube rouge")
for p in ((954, 328), (956, 329), (951, 329)):
    for q in ((908, 150), (908, 156), (912, 152)): X, e = croise(p, q); print("LVYd", p, "LVY1", q, np.round(X, 2), "ecart %.2f" % e)
def sur_x(q, x): return np.round(B.sur_plan(np.array([q], float), 0, x)[0], 2)
for nom, q in (("pointe haut", (932, 155)), ("pointe bas", (929.5, 177)), ("tube haut", (930.5, 179)), ("tube bas", (927, 238)), ("rouge haut", (926.5, 240)), ("rouge bas", (925, 267)), ("poignee v 330", (925, 330))): print("  purgeur x 1.5 : %-14s %s" % (nom, sur_x(q, 1.5)))
for nom, q in (("haut", (908, 152)), ("sous le T", (909, 180)), ("reflet 1", (910, 215)), ("milieu", (908, 240)), ("reflet 2", (911, 289)), ("bas visible", (906, 292)), ("bord gauche", (903, 200)), ("bord droit", (917, 200)), ("T gauche", (884, 168)), ("T droite", (922, 168))): print("  tube rouge x -2.6 : %-14s %s" % (nom, sur_x(q, -2.6)))
import mouv_fus_coffre as K
_yb = np.array([-9.0, 4.0]); _pa = np.polyfit(_yb, [K.bord(y, False) for y in _yb], 1); print("paroi arriere a y 5, 0, -5, -8 :", np.round(np.polyval(_pa, [5, 0, -5, -8]) + .145, 2))
