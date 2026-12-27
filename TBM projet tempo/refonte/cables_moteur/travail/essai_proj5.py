from bouche2 import *
for u, w in ((1365, 512), (1420, 522), (1480, 533), (1560, 545), (1620, 556), (1680, 563), (1720, 570)): print((u, w), [(x, *croise("865d", u, w, "x", x).round(2).tolist()[1:]) for x in (17.0, 17.6, 18.2, 18.8)])
B = PB._struts(1)["haut"]
for s in (65.5, 66.5, 67.5, 68.5): print("bras", S(PB._au(B, s)[0]))
print("fil noir", np.array(png("865d", [V(15.74, 10.99, 66.15), V(16.15, 11.06, 66.62), V(16.92, 10.99, 67.58)])).round().tolist())
