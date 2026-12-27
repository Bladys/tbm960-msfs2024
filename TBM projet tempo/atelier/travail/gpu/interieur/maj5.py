f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:100]); t = t.replace(a, b)


rem("(s, ZD - 52 - .6 * o, r + 37), (s - 13, ZD - 68 - o, r + 48), (1068 - .2 * o, ZD - 68 - o, 156), (1044, ZD - 40 - o, 184), (1022, zk - 15, 203)] + L", "(s - 1, ZD - 54 - .7 * o, r + 37), (s - 12, ZD - 71 - o, r + 52), (1064 + .2 * o, ZD - 74 - o, 162), (1043, ZD - 58 - o, 180), (1029, ZD - 27 - o, 195), (1013, zk - 9, 205)] + L")
rem("L = [(1000, zk - 1, lk), (975, zk, lk), (t + 40, zk, lk)] if i else []", "L = [(992, zk, lk), (t + 40, zk, lk)] if i else []")
rem("fil([(s, 1112, 137), (s + 2, 1106, 152), (s - 4, 1090, 150), (300 + 6 * i, 1180, 30), (300 + 6 * i, zc - 8, -18)], 1.6, 4, C[i], 40, False)", "fil([(s, 1111, 138), (s - 3, 1107, 149), (s - 10, 1094, 151), (s - 18, 1084, 132), (s - 26, 1090, 62), (300 + 6 * i, 1180, 34), (300 + 6 * i, zc - 8, -18)], 1.6, 4, C[i], 30, False)")
rem('(1438, 1202, r + 30), (1440, 1216, r + 28)], 2.4, 6, "gaine_noire", 32, False)', '(1438, 1202, r + 30), (1440, 1216, r + 28)], 2.4, 6, "gaine_noire", 22, False)')
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t))
