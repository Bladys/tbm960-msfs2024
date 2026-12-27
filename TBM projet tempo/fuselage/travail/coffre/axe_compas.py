# axe du compas a gaz (porte ouverte) : intersection des deux plans camera/axe image de LVYd et LVY1, puis place des reperes le long de l'axe
from camera import *
A, B = charge("LVYd_j"), charge("LVY1_j")
D = np.array([(871.7, 180), (870, 190), (867.3, 200), (864.7, 210), (862.4, 220), (860.5, 230), (858, 240), (855, 250), (853.2, 260), (850.5, 270)]); Y = np.array([(481.5, 20), (481.2, 60), (479.5, 180), (478.5, 200), (477.3, 250), (477.2, 280), (477, 300), (476.65, 330), (476, 350), (475.5, 370), (474.75, 390), (474.5, 400)])
def plan(c, P): d = c.rayon(P); n = np.linalg.svd(d)[2][2]; return n, c.pos @ n, np.degrees(np.arcsin(np.abs(d @ n))).max()
n1, k1, e1 = plan(A, D); n2, k2, e2 = plan(B, Y); u = np.cross(n1, n2); u /= np.linalg.norm(u); u = u if u[1] > 0 else -u; p = np.linalg.lstsq(np.stack([n1, n2, u]), np.array([k1, k2, 0]), rcond=None)[0]
def a_y(y): return p + u * (y - p[1]) / u[1]
print("ecarts angulaires", round(e1, 3), round(e2, 3), " angle entre plans %.1f" % np.degrees(np.arccos(abs(n1 @ n2)))); print("direction", np.round(u, 4))
for y in (8, 6, 4, 2, 0, -2, -4, -5): q = a_y(y); print("  y %5.1f  x %.2f a %.2f   LVYd %s  LVY1 %s" % (y, q[0], q[2], np.round(A.proj(q)[0], 1), np.round(B.proj(q)[0], 1)))
def au(c, axe, v):      # point de l'axe 3D dont l'image a la coordonnee v
    t = np.linspace(-9, 14, 4000); Q = np.array([a_y(s) for s in t]); w = c.proj(Q)[:, axe]; i = int(np.argmin(np.abs(w - v))); return Q[i]
for nom, c, v in (("rotule basse", B, 428), ("bout de l'embout bas", B, 437), ("haut de l'embout bas", B, 416), ("fin du corps LVY1", B, 266), ("fin du corps LVYd", A, 261), ("manchon bas LVY1", B, 184), ("manchon haut LVY1", B, 140), ("manchon bas LVYd", A, 232), ("manchon haut LVYd", A, 221), ("epaule LVY1", B, 22), ("bague du col LVY1", B, 12), ("bague du col LVYd", A, 174), ("tete LVYd", A, 167)): q = au(c, 1, v); print("%-24s %s" % (nom, np.round(q, 2)))
import mouv_fus_coffre as K
for nom, M in (("commun", None),):
    P = F.etat(soute=1)["PORTE_SOUTE"]; H = F.applique(P, K.VERIN_PORTE); print(nom, "mon compas : porte", np.round(H, 2), "cadre", np.round(K.VERIN_CADRE, 2), " LVYd", np.round(A.proj(np.array([H, K.VERIN_CADRE])), 1).tolist(), " LVY1", np.round(B.proj(np.array([H, K.VERIN_CADRE])), 1).tolist())
