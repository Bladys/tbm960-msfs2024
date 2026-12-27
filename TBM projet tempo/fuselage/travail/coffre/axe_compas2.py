# compas ouvert : ajustement des deux rotules sur LVYd et LVY1 (x de LVY1 corrige du biais mesure sur la levre avant), contour corrige
from camera import *
A, B = charge("LVYd_j"), charge("LVY1_j")
F._PAN["soute"] = (1, 95, [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)], [2.4, 2.2, 2.7, 2.7]); F._MEMO.clear(); F.AXES["PORTE_SOUTE"] = ((24.763, 8.283, -79.0), (25.326, 7.805, -90.6), -112.0)
import mouv_fus_coffre as K
D = np.array([(871.7, 180), (870, 190), (867.3, 200), (864.7, 210), (862.4, 220), (860.5, 230), (858, 240), (855, 250), (853.2, 260), (850.5, 270)]); Y = np.array([(481.5, 20), (481.2, 60), (479.5, 180), (478.5, 200), (477.3, 250), (477.2, 280), (477, 300), (476.65, 330), (476, 350), (475.5, 370), (474.75, 390), (474.5, 400)], float)
biais = lambda y: .9 + (np.asarray(y) - 150) * .018
Yc = Y + np.c_[biais(Y[:, 1]), np.zeros(len(Y))]; bas = np.array([475.3 + biais(428), 428.0]); P = F.etat(soute=1)["PORTE_SOUTE"]
def dist(c, O, Q, M): a, b = c.proj(np.array([O, Q])); n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a); return (M - a) @ n
def ajuste(a_bas, y_haut=166.0):
    def r(q): O, Q = q[:3], np.array([q[3], q[4], a_bas]); return np.r_[dist(A, O, Q, D), dist(B, O, Q, Yc) * .7, (B.proj(Q)[0] - bas) * .5, (A.proj(O)[0, 1] - y_haut) * .7]
    s = least_squares(r, [28.3, 8.2, -78.7, 22.8, -4.2]); O = s.x[:3]; Q = np.array([*s.x[3:], a_bas]); V = F.applique(np.linalg.inv(P), O); p0 = V; k = K.KS; q = k.de_points([V])[0]; prof = None
    print("a bas %.2f : haut ouvert %s  ferme %s (bord avant - %.2f)  bas %s  longueur ouvert %.2f ferme %.2f  ecarts LVYd %.1f px  LVY1 %.1f px  bas LVY1 %s" % (a_bas, np.round(O, 2), np.round(V, 2), K.bord(V[1]) - V[2], np.round(Q, 2), np.linalg.norm(O - Q), np.linalg.norm(V - Q), np.abs(dist(A, O, Q, D)).max(), np.abs(dist(B, O, Q, Yc)).max(), np.round(B.proj(Q)[0] - bas, 1)))
    return O, Q, V
for a in (-75.3, -75.6, -76.0, -76.35, -76.7): ajuste(a)
print("actuel : ouvert", np.round(F.applique(P, K.VERIN_PORTE), 2), "bas", np.round(K.VERIN_CADRE, 2)); O, Q = F.applique(P, K.VERIN_PORTE), K.VERIN_CADRE; print("ecarts actuels LVYd", np.round(dist(A, O, Q, D), 1).tolist(), "LVY1", np.round(dist(B, O, Q, Yc), 1).tolist())
