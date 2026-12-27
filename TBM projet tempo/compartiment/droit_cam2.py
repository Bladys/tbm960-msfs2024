from droit_cam import *
for f in (2900, 3076, 3200):
    for im in ("d2", "d4"):
        q, co = cale(im, f); print(f, im, "pos", q[4:7].round(1), "cout %.1f" % co, res(q, im, True))
        if CERCLE[im]: print("  cercle", pres(np.array(CERCLE[im]), cam(q, CE)[0]).round(1), "joint", pres(np.array(COUT[im]), cam(q, LT)[0]).round(1))
