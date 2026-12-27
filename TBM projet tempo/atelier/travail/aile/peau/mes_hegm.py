"""points de la peau vus sur F-HEGM : (x, v) par moindres carres"""
from rayons import *
np.set_printoptions(suppress=True, precision=2, linewidth=170)
f, p, o = S.camera("hegm2"); K = 2460 / 1700; z = lambda u, v: np.array([3300 + u * K, 1000 + v * K])
def sur(px, x0, v0):
    B = None
    for v in v0:
        r = least_squares(lambda q: p(G.PEAU.point(np.array([[-q[0], q[1]]]), .02))[0] - px, [x0, v], x_scale=[1, .5]); n = G.PEAU.normale(np.array([[-r.x[0], r.x[1]]]))[0]; X = G.PEAU.point(np.array([[-r.x[0], r.x[1]]]))[0]; vis = float((o - X) @ n) > 0
        if vis and (B is None or r.cost < B[0]): B = (r.cost, r.x, X)
    return B
vh = lambda x: float(G.uv(x, float(G.BOUDIN_H(x)), "h")[0, 1]); vb = lambda x: float(G.uv(x, float(G.BOUDIN_B(x)), "b")[0, 1]); print("bords du boudin a x 184 : v", vh(184.), vb(184.))
print("bout interieur du boudin 3G (bord noir)")
for q in [(262, 254), (240, 285), (200, 345), (165, 410), (140, 480), (135, 530), (150, 575), (180, 605), (222, 630)]:
    b = sur(z(*q), 185, (-6, -4, -2, 0, 1, 2)); print(q, "x %.2f v %.2f" % tuple(b[1]), "a %.2f y %.2f" % (b[2][2], b[2][1]), "residu %.1f" % np.sqrt(2 * b[0]))
print("bord du collier (trait gris) :")
for q in [(155, 262), (100, 400), (78, 500), (110, 580), (200, 640)]:
    b = sur(z(*q), 183, (-6, -4, -2, 0, 1, 2)); print(q, "x %.2f v %.2f" % tuple(b[1]), "a %.2f" % b[2][2], "residu %.1f" % np.sqrt(2 * b[0]))
print("plaque ronde (x 190,0 a -139,4 dans les cotes)"); C = []
for q in [(625, 640), (640, 626), (700, 613), (800, 605), (900, 600), (1000, 597), (1100, 597), (1165, 599), (1190, 603)]:
    b = sur(z(*q), 190, (3, 5, 8)); C.append([b[2][0], b[2][2]]); print(q, "x %.2f a %.2f" % (b[2][0], b[2][2]), "residu %.1f" % np.sqrt(2 * b[0]))
C = np.array(C); r = least_squares(lambda q: np.hypot(C[:, 0] - q[0], C[:, 1] - q[1]) - 186 / 50.8, [191, -139]); print("centre", r.x, "residus", r.fun)
print("vis basses : x mesurees", np.load(S.TR + "peau/cam_hegm.npz")["xb"])
