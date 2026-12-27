import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas"); from rayon import *
for w in (-.1, .1): print("trou du compas haut", w, np.round(coupe("6prd11_f", .6012, .520, "COMPAS_HAUT", MH, 2, w), 3))
for w in (-.4, -.3, -.2, -.15): print("boule", w, np.round(coupe("6prd11_f", .6936, .5375, "COMPAS_HAUT", MH, 2, w), 3))
for w in (-.45, -.35, -.25): print("sommet du collier", w, np.round(coupe("6prd11_f", .52 + .28 * (1480 - 1010) / 1000, .38 + .32 * 315 / 914, "COMPAS_HAUT", MH, 2, w), 3))
g = lambda px, py: (.26 + .24 * px / 1000, .12 + .30 * py / 996)
for n, px, py, w in (("trou bas", 645, 685, .1), ("bord du collier bas", 250, 655, .3), ("haut du bout", 265, 262, .1), ("haut du bout", 265, 262, .3), ("manchon", 120, 640, -.2), ("manchon", 120, 640, -.35), ("bas du bout, bord", 165, 520, .1)): print(n, w, np.round(coupe("a08_f", *g(px, py), "COMPAS_BAS", MB, 2, w), 3))
