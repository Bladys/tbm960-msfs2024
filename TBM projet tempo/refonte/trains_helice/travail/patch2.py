p = "vus_lots.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
r("k = K[i]; X = lance2(tri, k, L, H, 0); t = X[..., 0].astype(int); t = t[t >= 0]; vu += np.bincount(t, minlength=len(tri)); Y = lance2(tri, k, L, H, 1);", "k = K[i]; Y = lance2(tri, k, L, H, 1);")
r("b = np.bincount(q[de], minlength=len(tri));", "vu += np.bincount(q[~de], minlength=len(tri)); b = np.bincount(q[de], minlength=len(tri));")
open(p, "w", encoding="utf-8").write(s)
