exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/ed2.py", encoding="utf-8").read().split("\ned(")[0])
f = "pieces_fus_porte_cabine.py"; s = open(D + f, encoding="utf-8", newline="").read()
a = s.index("    R = Piece()\n    for a in A_CR:\n        M_, h = rep_gache(a)"); b = s.index("# ------------------------------------------------------------------ 5. bas de la porte")
s = s[:a] + '''    R = Piece(); ecrou = lambda r: bloc(cercle(0, 0, r, 6), 0, .15, .03)
    galet = revolution([(-.605, 0), (-.605, .325), (-.51, .35), (-.50, .355), (-.455, R_GALET), (.455, R_GALET), (.50, .355), (.51, .35), (.605, .325), (.605, 0)], 22, "bronze", fins=["caoutchouc_noir"] * 3 + ["bronze"] * 3 + ["caoutchouc_noir"] * 3)
    for a in A_CR:
        M_, h = rep_gache(a); q = bloc(rect(1.04, 3.55, .18, 0, 0, 45), 0, .11, .035, "peinture_noire").T(tra(0, -h, 0) @ rot("X", -90)) + galet
        for sg in (1, -1):
            q = q + bloc(adouci([(-.47, 0), (.47, 0), (.40, h - .02), (.24, h + .22), (-.24, h + .22), (-.40, h - .02)], [0, 0, .16, .18, .18, .16], 45), -.085, .085, .03, "peinture_noire", bas=.03).T(tra(0, -h + .02, sg * .71)); e = ecrou(.25); e.m = ["visserie"] * len(e.m); q = q + e.T(tra(0, 0, sg * .79) @ rot("X", 0 if sg > 0 else 180))
            for x in (-.30, .30): e = ecrou(.20); e.m = ["cadmium_jaune"] * len(e.m); q = q + e.T(tra(x, -h + .11, sg * 1.38) @ rot("X", -90) @ rot("Z", 12 + 40 * x))
        R = R + q.T(M_)
    return R


''' + s[b:]
def r(x, y):
    global s
    assert s.count(x) == 1, (s.count(x), x[:120]); s = s.replace(x, y)
r("g = np.radians(np.linspace(-95, 155, 10)); k = [i for i", "g = np.radians(np.linspace(-90, 150, 8)); k = [i for i")
r("_YC, _XC = [-15.80, -14.9, -13.6, -12.0, -10.0, -6.0, -2.0, 3.0, 7.0, 9.42], [21.25, 21.45, 21.80, 22.15, 22.62, 23.12, 23.35, 23.42, 23.42, 23.42]", "_YC, _XC = [-15.80, -14.9, -13.6, -12.0, -10.0, -6.0, -2.0, 9.42], [21.25, 21.45, 21.80, 22.15, 22.62, 23.12, 23.38, 23.42]")
open(D + f, "w", encoding="utf-8", newline="").write(s); print("ok")
