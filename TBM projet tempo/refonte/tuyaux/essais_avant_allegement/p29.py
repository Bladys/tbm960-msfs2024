import sys; sys.dont_write_bytecode = True
from atelier import *
exec(open(MOI + "essais/p28.py", encoding="utf-8").read().split("print(len(T))")[0].replace("import sys; sys.dont_write_bytecode = True\n", ""))
G = [i for i in range(len(N)) if N[i].startswith("CAPOT")]; T, N = T[G], N[G]
for s in (26, 27, 28, 28.5, 29, 29.5, 30, 30.5, 31, 31.5, 32): print("gauche s", s, [(y, [(round(t, 2), n) for t, n in rayon(np.array([10.0, y, s]), np.array([1.0, 0, 0]))[:3]]) for y in (0.5, 2.5, 4.5)])
for p in ((16.3, 2.5, 31), (16.5, 2.48, 31), (16.85, 2.5, 29.9), (17.5, 2.5, 29), (18.9, 2.4, 28.3), (16.7, 2.55, 30), (16.9, 2.65, 29), (17.1, 2.75, 28), (16.5, 1.6, 29.5), (16.5, .5, 28.5)):
    print(p, {v: tuple(int(t) for t in pix(v, np.array([p]))[0][0]) for v in ("873", "906", "874", "854", "865d", "865g")})
