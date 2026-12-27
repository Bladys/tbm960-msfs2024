from relief_test import *
print("x de la face de la garniture claire devant le levier leve")
for a in (-133.0, -132.3, -131.6):
    for y in (7.0, 8.5, 9.5, 10.5, 11.0, 11.5, 12.0, 12.4):
        x = np.arange(20.0, 25.9, .01); P = np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1); h = np.nonzero(np.minimum(f_haut(P), f_bas(P)) < 0)[0]; r = REL(P[h[:1]]) if len(h) else None; print("a %.1f y %.1f : x %.2f" % (a, y, x[h[0]] if len(h) else 0), "" if r is None else "D %.2f w %.2f" % (r[10][0], r[4][0]), end="   ")
    print()
