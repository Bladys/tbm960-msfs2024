import sys; sys.dont_write_bytecode = True
from atelier import *
sys.path.insert(0, MOI + "essais"); import neuf2 as N
Q = N._q2(); H = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
P = [(-1.31, 4.96, 2.05), (1.24, 4.96, 2.05), (-1.31, 4.96, .88), (1.24, 4.96, .88), (-1.31, 4.0, 2.05), (-1.06, 2.6, 2.05), (0, -2.55, 1.32), (0, -2.55, -1.32)]
for v in ("906", "874", "873", "865g"): print(v, [tuple(int(t) for t in q) for q in pix(v, H2S(np.array([N._l(H, *p) for p in P])))[0]])
