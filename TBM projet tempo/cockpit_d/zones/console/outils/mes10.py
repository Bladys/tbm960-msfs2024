import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from mes7 import *
def lev(n, uv, x):
    """pixels -> (t, r) mm dans le repere de la manette, sur le plan x (mm)"""
    P = sur_plan(n, uv, [x / MM, 0, 0], [1, 0, 0]); th = np.radians(TH[n]); y, a = (P[:, 1] - YC) * MM, -(P[:, 2] - AC) * MM; return np.stack([-y * np.sin(th) + a * np.cos(th), y * np.cos(th) + a * np.sin(th)], 1).round(1).tolist()
fE = lambda L: np.array(L, float) / 4 + (3690, 2540)
print("tige : avant haut/bas, arriere haut/bas (x=8.3)", lev("E", fE([(330, 830), (232, 1130)]), 8.3), lev("E", fE([(912, 1000), (845, 1200)]), 5.))
print("plaque : ligne arriere haut, bas ; bas (E px)", lev("E", [(3836.5, 2770), (3803, 2860), (3757, 2838), (3737, 2824)], 9.8))
print("vis de la plaque", lev("E", fE([(375, 1110)]), 9.8), "diam mm", 95 / 4 / 117 * MM)
print("palette gachette : bout, contour (x=17.8)", lev("E", fE([(20, 960), (45, 918), (90, 912), (215, 1035), (205, 1080), (165, 1092), (118, 1000)]), 17.8))
print("attache de la gachette : haut, gorge", lev("E", fE([(165, 870), (270, 860), (300, 930), (240, 1000), (270, 1090), (190, 1105)]), 11.))
print("B : tige bords (y=1700), palettes", [sur_plan("B", [(u, 1680)], [0, 5.0, 0], [0, 1, 0])[0].round(3).tolist() for u in (2662, 2742, 2762, 2765, 2960, 2965, 2982, 3092)])
print("B : bas des plaques laterales, plan t ?", lev("B", [(2752, 1815), (2975, 1822)], 9.), lev("B", [(2752, 1815), (2975, 1822)], -9.))
