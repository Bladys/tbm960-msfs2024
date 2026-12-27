import inspect
print(inspect.getsource(E.serre)); print(E.HAUT_S)
y0, y1 = 95.64, float(E.Y_JS(-368.8)) + .04; a0, a1 = float(E.ba_derive(y0)), float(E.A_SAUMON(y1)); print(y0, y1, a0, a1)
src = inspect.getsource(E.saumon).replace("    e = P[:, -1]; g = ", "    return P, N, t, hh\n    e = P[:, -1]; g = ")
exec(src, E.__dict__); P, N, t, hh = E.saumon(); print(P.shape, "t", np.round(t, 4))
for j in (0, 1, 2, 3, 5, 8, 12, 20): print("col", j, "t %.4f" % t[j]); print(np.round(np.c_[hh[:, j], P[:, j]], 3).tolist())
