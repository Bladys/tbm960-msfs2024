from coupe import *
import mouv_fus_escalier as K, cotes_fuselage as F
V = charge("voisins.npz"); ims = []
print("U0", K.MP_U0, "P1", K.MP_P1, "P2", K.MP_P2, "B", K.MP_B)
haut = [K.MP_A, K.MP_U0, K.MP_P1, K.MP_P2]; bas = [K.MP_P1, K.MP_C, K.MP_B]
def fig(a, etats, sortie, cadre=(18, -30, 30, 3), ech=44):
    L = [(n, segments(v, t, (0, 0, a), (1, 0, 0), (0, 1, 0))) for n, g, m, v, t in V]; C = []
    for (h_, b_), col in etats:
        for P, g in ((haut, "MP_HAUT"), (bas, "MP_BAS")):
            q = F.applique(K.place_mp(g, h_, b_), np.array([(*p, a) for p in P]))[:, :2]; C.append((q, col, False))
    trace(L, sortie, cadre, ech, "a = %.1f" % a, C); return Image.open(T_ + sortie).copy()
E = [((0, 0), (220, 0, 0)), ((.25, 0), (230, 150, 0)), ((.5, 0), (200, 200, 0)), ((.75, 0), (0, 160, 0)), ((1, 0), (0, 0, 220)), ((1, .5), (120, 0, 200)), ((1, 1), (0, 0, 0))]
ims = [fig(a, E, "mp.png") for a in (-119.1, -121.2, -123.6)]
w, h = ims[0].size; im = Image.new("RGB", (3 * w, h))
for i, q in enumerate(ims): im.paste(q, (w * i, 0))
im.save(T_ + "mp3.png"); print(im.size)
