from relief_test import *
np.set_printoptions(precision=2, suppress=True)
t = time.time(); P = np.random.default_rng(1).uniform((15, -11, -146), (26, 28, -113), (200000, 3)); a = f_haut(P); b = f_bas(P); c = f_acc(P); print("%.1f s" % (time.time() - t), (a < 0).mean(), (b < 0).mean(), (c < 0).mean(), "haut et bas", ((a < -.01) & (b < -.01)).sum(), "bas et acc", ((b < -.1) & (c < -.1)).sum())
for y, aa in ((11, -132), (12.5, -141.5), (15, -142.5), (20, -142.5), (26.5, -138), (20.5, -124), (10, -122), (9, -128), (7.5, -128), (6, -136), (3, -135), (0, -136), (-5, -130), (-6, -122), (-1, -122), (5.6, -118.6), (4.5, -116.3)):
    s = "a %.1f y %.1f " % (aa, y)
    for n, f in (("haut", f_haut), ("bas", f_bas), ("acc", f_acc)):
        try: p, z = pose_sur(f, (14.5, y, aa), (1, 0, 0)); s += " %s x %.2f n %s" % (n, p[0], z.round(2))
        except SystemExit: pass
    print(s)
