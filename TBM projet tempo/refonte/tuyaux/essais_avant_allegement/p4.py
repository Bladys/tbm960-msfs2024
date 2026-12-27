from plan import *
import neuf1, neuf2
np.set_printoptions(suppress=True, precision=2)
W = PA._repere_radiateur()
f = lambda M, *p: (M @ np.array([*p, 1.0]))[:3]
av = lambda p: (round(float(p[0]), 2), round(float(p[1]), 2), round(float(-3.85 - p[2]), 2))
for a in (-5.2, -4.75, -2, 0, 2, 4.75, 5.2):
    print(a, [av(f(W, a, b, c)) for b, c in ((2.42, -.25), (2.42, 1.0), (2.2, -1.45))])
# ligne basse : centre pres de la jambe
import inspect
print(inspect.signature(neuf1._ligne_basse), inspect.signature(neuf1._bas))
for t in np.arange(0, 60, 2.5):
    try: print(round(t, 1), av(neuf1._ligne_basse(t)), end="  ")
    except Exception as e: print("fin", t, e); break
print()
for q in ((1.75, -1.6, .75), (1.75, -1.6, .2), (1.75, -1.2, .3), (2.05, -1.6, .2), (1.75, -1.9, 1.2)): print(q, av(PA._l(QN_, *q)))
