from coupe import *
import mouv_fus_escalier as K, cotes_fuselage as F
V = charge("voisins.npz"); ims = []
def seg_en_y(P0, P1, y):
    if (P0[1] - y) * (P1[1] - y) > 0: return None
    t = (y - P0[1]) / (P1[1] - P0[1]); return P0[0] + t * (P1[0] - P0[0])
for y in (9.6, 5.0, .5, -2.0, -7.0, -12.0):
    L = [(n, segments(v, t, (0, y, 0), (1, 0, 0), (0, 0, -1))) for n, g, m, v, t in V]; C = []
    for c, col in ((0, (220, 0, 0)), (1, (0, 0, 0))):
        M = K.place_rampe("RAMPE", c); a, b = (F.applique(M, (*p, K.A_R)) for p in (K.R_RAC, K.R_BOUT)); x = seg_en_y(a, b, y)
        if x is not None: C.append(([(x + .385 * np.cos(s), 196.75 + .385 * np.sin(s)) for s in np.linspace(0, 6.28, 20)], col, True))
    C.append(([(16.6, 195.9), (24.0, 195.9), (24.0, 198.6), (16.6, 198.6)], (0, 160, 0), True))
    trace(L, "h.png", (16.5, 193.5, 27.5, 201), 62, "y = %.1f (e2 = -a)" % y, C); ims.append(Image.open(T_ + "h.png").copy())
w, h = ims[0].size; im = Image.new("RGB", (3 * w, 2 * h))
for i, q in enumerate(ims): im.paste(q, (w * (i % 3), h * (i // 3)))
im.save(T_ + "h6.png"); print(im.size)
