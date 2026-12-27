import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
from sup_riat import *
np.set_printoptions(suppress=True, precision=2, linewidth=170)
ext = lambda u, v: np.array([1950 + u / 1.7, 1400 + v / 1.7]); inn = lambda u, v: np.array([2150 + u / 1.7, 2150 + v / 1.7])
def inv(q, x=100.0, a=-150.0):
    for _ in range(40):
        F = lambda x, a: proj([[x, float(G.y_bas(np.clip(x, 29.7, 239.5), a)), a]])[0] - q
        f0 = F(x, a); J = np.stack([(F(x + .01, a) - f0) / .01, (F(x, a + .01) - f0) / .01], 1); d = np.linalg.solve(J, -f0); d = np.clip(d, -20, 20); x, a = x + d[0], a + d[1]
        if np.abs(d).max() < 1e-4: break
    return x, a
def plan_t(rail, x, a): P0 = np.array([x, float(G.y_bas(x, a)), a]); return float((P0 - np.asarray(rail.pt(0, 0, 0))) @ G.U_VOLET) * 25.4
L = [("bout int. aileron", ext, [(600, 583), (650, 573), (700, 565), (750, 556)], G.RAIL_E), ("carenage E, base cote bout (nez)", ext, [(470, 603), (520, 597), (560, 592)], G.RAIL_E), ("carenage E, bord de la platine cote fuselage", ext, [(480, 636)], G.RAIL_E),
     ("carenage C, base cote bout", ext, [(1005, 1468), (1040, 1452), (1080, 1443), (1130, 1437), (1190, 1433), (1240, 1431)], G.RAIL_C), ("carenage C mobile, base cote bout", inn, [(905, 156), (1000, 160), (1100, 163)], G.RAIL_C),
     ("carenage I, base cote bout", inn, [(1110, 962), (1150, 945), (1200, 937), (1250, 931), (1300, 926), (1345, 922)], G.RAIL_I), ("carenage I mobile, base cote bout", inn, [(1395, 921), (1500, 926), (1600, 931)], G.RAIL_I),
     ("joint karman / peau", inn, [(500, 1002), (560, 1002), (640, 1001), (720, 998), (800, 995), (870, 992), (940, 988), (1010, 980)], None), ("joint du bout d'aile", ext, [(57, 203), (128, 197), (197, 191), (270, 186), (400, 172), (500, 157)], None),
     ("ouverture du train : cote bout", inn, [(600, 517), (700, 511), (800, 507)], None), ("ouverture : bord arriere", inn, [(880, 545), (925, 625), (985, 690)], None), ("ouverture : cercle de la roue", inn, [(712, 850), (740, 925), (800, 965), (880, 988), (980, 975), (1045, 935), (1066, 880)], None), ("saumon coin", ext, [(18, 213)], None)]
for nom, c, pts, r in L:
    print(nom)
    for q in pts:
        x, a = inv(c(*q), 100, -155); print("    px %s -> x %.2f a %.2f %s" % (q, x, a, "t %.0f mm" % plan_t(r, x, a) if r is not None else ""))
