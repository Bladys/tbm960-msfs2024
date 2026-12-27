from composantes import *
L = [c for c in composantes("TRAIN") if c["noeud"].startswith("ROUE_DETAIL")]; L.sort(key=lambda c: -len(c["T"]))
for c in L[:14]: a, b = c["V"].min(0), c["V"].max(0); print(len(c["T"]), "taille", (1e3 * (b - a)).round(1), "centre", ((a + b) / 2).round(4))
pn = L[0]; ce = (pn["V"].min(0) + pn["V"].max(0)) / 2; print("centre roue", ce.round(4), "rayon pneu", (np.hypot(pn["V"][:, 1] - ce[1], pn["V"][:, 2] - ce[2]).max() * 1e3).round(1), "largeur", 1e3 * np.ptp(pn["V"][:, 0]).round(4))
for c in L[1:3]:
    V = c["V"]; r = 1e3 * np.hypot(V[:, 1] - ce[1], V[:, 2] - ce[2]); x = 1e3 * np.abs(V[:, 0] - ce[0]); print("demi-jante", len(c["T"]), "rayon max", r.max().round(1))
    for a in range(20, 90, 5):
        g = (r >= a - 2.5) & (r < a + 2.5)
        if g.any(): print("   r %2d mm : face exterieure a x = %.1f mm (n %d)" % (a, x[g].max(), g.sum()))
