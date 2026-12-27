from rayons import *
np.set_printoptions(suppress=True, precision=2, linewidth=170)
f, p, o = S.camera("hegm2"); z = lambda u, v: np.array([3340 + u / 2.5, 1280 + v / 2.5])
def sur(px, x0=184, v0=(-6, -5, -4, -3, -2, -1, 0, 1, 2, 3), h=.02):
    B = None
    for v in v0:
        r = least_squares(lambda q: p(G.PEAU.point(np.array([[-q[0], q[1]]]), h))[0] - px, [x0, v], x_scale=[1, .5]); n = G.PEAU.normale(np.array([[-r.x[0], r.x[1]]]))[0]; X = G.PEAU.point(np.array([[-r.x[0], r.x[1]]]))[0]; vis = float((o - X) @ n) > 0
        if vis and (B is None or r.cost < B[0] - 1e-6): B = (r.cost, r.x, X)
    return B
for nom, pts in (("boudin (bord noir)", [(848, 215), (700, 420), (560, 640), (470, 840), (400, 1040), (380, 1190), (395, 1300), (440, 1390), (540, 1490), (610, 1540), (685, 1583)]), ("pied du collier (bord droit de la bande grise)", [(605, 240), (455, 480), (375, 620), (300, 800), (250, 950), (215, 1100), (205, 1230)])):
    print(nom)
    for q in pts: b = sur(z(*q)); print("  ", q, "x %.2f v %.2f a %.2f" % (*b[1], b[2][2]), "residu %.1f" % np.sqrt(2 * b[0]))
for x in (183.5, 184.0): print("bords du modele a x", x, ": v", float(G.uv(x, float(G.BOUDIN_H(x)), "h")[0, 1]), float(G.uv(x, float(G.BOUDIN_B(x)), "b")[0, 1]))
