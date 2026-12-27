import sys; sys.dont_write_bytecode = True
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais/p24.py", encoding="utf-8").read().split("S0 = 1\n")[0]); S0 = 1
from formes import souple
C = H2S(np.array(N._bas(46.5))[None])[0]; z = np.concatenate([[19.5, -3.9, 51.85], [20.5, -7.35, 48.85], C, [2.75, 1.35]]); P = axe(z, .05); L = longueur(P); print("longueur", L[-1].round(2))
A_ = [A0, A1] + [np.array([np.interp(t, L, P[:, k]) for k in range(3)]) for t in list(np.arange(1.25, L[-1] - .9, .62)) + [L[-1] - .55, L[-1]]]
print("points", [q.round(2).tolist() for q in A_])
B = souple(A_, .12); axe0 = axe
def axe(z, pas=.15): return B
for k, e in residus(z, .5, True).items(): print("   ", k, e)
