from plans import *
b = [sur_plan(CAMS["D"], [np.array(p, float)], *plan("bas"))[0] for p in ((1744, 2341), (1802, 2338))]; print("bossage du frein de parc, bas (D) :", [H(p)[0].round(2).tolist() for p in b], "largeur %.2f in" % abs(b[0][0] - b[1][0])); x0 = (b[0][0] + b[1][0]) / 2
c = CAMS["E"]; o = H(c[:3])[0]
def surx(u, v, x):
    p = np.array([1650 + (u - 28) / 1.8, 2350 + (v - 28) / 1.8]); d = H(c[:3] + rayon(c, [p])[0])[0] - o; return o + (x - o[0]) / d[0] * d
for n, u, v in (("bossage, coin bas", 1205, 672), ("bossage, pointe bas", 982, 670), ("pied de l'axe", 1025, 470), ("bout de l'axe", 1160, 470), ("poignee, milieu", 1215, 485), ("poignee, bout", 1280, 480), ("poignee haut", 1180, 345), ("poignee bas", 1215, 632)): q = surx(u, v, x0); print("%-22s x %.2f y %.2f a %.2f" % (n, *q))
p = lambda u, v: np.array([1650 + (u - 28) / 1.8, 2350 + (v - 28) / 1.8])
for n, u, v in (("repere OFF (E, plan bas)", 997, 260), ("bout de l'arc", 1165, 350), ("bossage haut g", 985, 312), ("bossage pointe bas", 982, 670), ("bossage coin bas d", 1207, 672)): q = H(sur_plan(CAMS["E"], [p(u, v)], *plan("bas"))[0])[0]; print("%-26s x %.2f y %.2f a %.2f" % (n, *q))
