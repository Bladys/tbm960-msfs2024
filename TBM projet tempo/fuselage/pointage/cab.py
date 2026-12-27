import sys, numpy as np
sys.path[:0] = [".", "../src"]
import surface_fuselage as S
from calque import calque, proj, rayon
# repere « portes » (arm, gauche, Z en m) -> H
def H(P): P = np.atleast_2d(np.asarray(P, float)); a = -159.75 - (P[:, 0] - 4.977) * 39.567; return np.c_[P[:, 1] / .0254, 20.83 + .0289 * (a + 159.75) + (P[:, 2] + .355) * 39.37, a]
def rot(X, A, B, phi):
    A, B = np.asarray(A, float), np.asarray(B, float); u = (B - A) / np.linalg.norm(B - A); V = np.asarray(X, float) - A; c, s = np.cos(np.radians(phi)), np.sin(np.radians(phi)); return A + V * c + np.cross(u, V) * s + np.outer(V @ u, u) * (1 - c)
AXE = (np.array([13.4, 33.55, -196.0]), np.array([12.75, 31.6, -240.0]))      # charniere de la porte cabine : points sur la peau, releves (bande) et photo d'usine (noeuds)
def bord(a0, a1, y0, y1, n=40):
    y = np.linspace(y0, y1, n); a = np.linspace(a0, a1, n); return np.array([S.flanc(yy, aa, 1, 0) for yy, aa in zip(y, a)])
if __name__ == "__main__":
    print("charniere sur la peau :", [np.round(S.flanc(y, a, 1, 0), 2) for y, a in ((33.3, -196), (31.4, -240))], "dos", S.toit(0, -196, 0), S.toit(0, -240, 0))
    E = np.array([(18.3, 29.8, -196.6), (25.3, 16.4, -196.3), (26.1, 2.0, -195.9), (24.6, -13.8, -195.4)])
    av = bord(-196.7, -195.6, 33.3, -16.7); ar = bord(-241.2, -238.3, 31.3, -18.0); bas = bord(-195.6, -238.3, -16.7, -18.0)
    for phi, c in ((-107, "#ff0000"), (-104, "#ffff00"), (-110, "#00ff00")):
        sgn = 1
        R_ = [rot(X, *AXE, phi) for X in (av, ar, bas)]; print(phi, "coin bas avant", np.round(R_[0][-1], 1), "coin bas arriere", np.round(R_[1][-1], 1))
        if phi == -107: L = [(X, c) for X in R_]
        else: L += [(R_[2], c)]
    PO = H([(5.92, 1.43, .55), (7.01, 1.45, .42), (5.995, 1.589, .749), (5.923, .48, -.165), (5.927, .691, .316), (6.969, .558, -.576), (6.96, .446, .080), (5.922, .658, -.624), (5.914, 1.074, -.899)]); print("points portes ->H", np.round(PO, 1).tolist())
    L += [(p[None], "#00ffff") for p in PO] + [(np.array(AXE), "#ff00ff")]
    calque("fhahf651", L, (2040, 640, 580, 640), "vues/cab1.jpg", taille=1700, gamma=1.2, ep=2)
