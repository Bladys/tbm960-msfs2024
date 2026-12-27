f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:100]); t = t.replace(a, b)


rem("exs([(LD - 2, ZP - 2), (LG, ZP - 2), (LG, ZP + 24), (LG - 2, ZP + 24), (LG - 2, ZP), (LD - 2, ZP)], S0, INC(ZP) + 4, TOLE)", "exs([(LD - 4, ZP - 2), (LG, ZP - 2), (LG, ZP + 24), (LG - 2, ZP + 24), (LG - 2, ZP), (LD - 4, ZP)], S0, INC(ZP) + 4, TOLE)")
rem("exl([(SA, ZP + 1), (INC(ZP + 1), ZP + 1), (INC(ZH), ZH), (SA, ZH)], LD - 2, LD, TOLE)", "exl([(SA - .6, ZP - .8), (INC(ZP - .8) + .6, ZP - .8), (INC(ZH) + .6, ZH), (SA - .6, ZH)], LD - 2, LD, TOLE)")
rem("(SA, LG - 2), (SA, LD)], ZP + 1, ZH, TOLE)", "(SA, LG - 2), (SA, LD)], ZP - .8, ZH, TOLE)")
rem("a, b = np.array([INC(ZP + 1), ZP + 1]), np.array([INC(ZH), ZH]); r = INC_N * 22\n    p = exl(ruban([a + [-24, 0], a, b, b + [20, 0]], -2)", "a, b = np.array([INC(ZP - .8), ZP - .8]), np.array([INC(ZH), ZH]); r = INC_N * 22\n    p = exl(ruban([a, b, b + [20, 0]], -2)")
rem("(s - 18, ZD - 68 - o, r + 52), (1056 - .5 * o, ZD - 64 - o, 172), (1030, zk - 26, 200)] + L", "(s - 13, ZD - 68 - o, r + 48), (1068 - .2 * o, ZD - 68 - o, 156), (1044, ZD - 40 - o, 184), (1022, zk - 15, 203)] + L")
rem("L = [(1004, zk - 4, lk), (980, zk, lk), (t + 40, zk, lk)] if i else []", "L = [(1000, zk - 1, lk), (975, zk, lk), (t + 40, zk, lk)] if i else []")
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t))
