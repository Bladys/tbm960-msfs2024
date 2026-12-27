import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from mes6 import *
    from mes7 import *
import cales
E_V = np.array([0, .1642, 1.]) / np.hypot(1, .1642); E_N = np.array([0, 1, -.1642]) / np.hypot(1, .1642); O = np.array([0, 2.24, -120.])
def dk2(n, uv, h=0.):
    P = cales.plan2(n, uv, O + E_N * h / MM, E_N) if n not in "EBDAF" else sur_plan(n, uv, O + E_N * h / MM, E_N); d = (P - O) * MM; return np.stack([d[:, 0], d @ E_V, d @ E_N], 1).round(1)
Vv = lambda L: [(130 + u / 2.4, v / 2.4) for u, v in L]; Zz = lambda L: [(280 + u / 2.3, 150 + v / 2.3) for u, v in L]; Jj = lambda L: [(280 + u / 2.3, v / 2.3) for u, v in L]
def pp(t, r): print("%-40s" % t, np.asarray(r)[:, :2].tolist())
pp("V coin av g du dos, bout de fente", dk2("V", Vv([(465, 380), (560, 385), (640, 378)]))); pp("Z coin av d du dos ; pli", dk2("Z", Zz([(970, 425), (880, 395), (970, 372), (1350, 480), (770, 310)]))); pp("J coin av g du dos", dk2("J", Jj([(365, 120), (420, 90), (540, 85)])))
pp("V pli", dk2("V", Vv([(235, 385), (400, 365), (600, 340)]))); pp("B pli, front du dos", dk2("B", [(2200, 1650), (2560, 1775), (2700, 1790), (3080, 1795), (3400, 1690), (2540, 1800)])); pp("D pli", dk2("D", [(2330, 2480), (2660, 2480)]))
print("--- volets, B sur le pont (x, v)"); G = dict(UPd=[(3735, 2385), (3735, 2455), (3697, 2520)], TOg=[(3592, 2400), (3600, 2433), (3657, 2440), (3583, 2550), (3600, 2578), (3645, 2590)], LDG=[(3742, 2545), (3742, 2605), (3655, 2715), (3630, 2730), (3583, 2710)], tige=[(3602, 2400), (3650, 2400)], barres=[(3442, 2397), (3558, 2397), (3437, 2543), (3554, 2543), (3430, 2698), (3549, 2698)], FLAPS=[(3505, 2790), (3683, 2790)])
for k, L in G.items(): pp(k, dk2("B", L))
B2 = lambda L: L
print("--- ailerons B"); pp("cadre", dk2("B", [(1840, 2660), (2337, 2660), (2337, 2885), (1840, 2885)])); pp("ouverture", dk2("B", [(1885, 2690), (2302, 2695), (2302, 2858), (1885, 2845)])); pp("arete centrale", dk2("B", [(2070, 2690), (2118, 2690), (2098, 2850), (2052, 2850)]))
print("--- D volets : palette haut, bas, tige ; hauteur ?"); 
for h in (0, 15, 25, 30): pp("B palette h=%d (hg hd bd bg, creux)" % h, dk2("B", [(3525, 2200), (3725, 2200), (3744, 2360), (3513, 2360), (3630, 2140), (3630, 2385), (3630, 2290)], h))
Dp = lambda L: [(2300 + u / 3.6, 2360 + v / 3.6) for u, v in L]
print("palette D/B triangulee :", [np.r_[tri("D", a, "B", b)[0].round(2), round(tri("D", a, "B", b)[1], 1)].tolist() for a, b in ((Dp([(1375, 735)])[0], (3630, 2140)), (Dp([(1375, 955)])[0], (3630, 2385)), (Dp([(1285, 930)])[0], (3513, 2362)), (Dp([(1462, 935)])[0], (3744, 2362)), (Dp([(1370, 870)])[0], (3630, 2290)))])
