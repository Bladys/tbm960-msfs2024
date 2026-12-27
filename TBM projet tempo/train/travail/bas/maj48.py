p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("t2, nz = union(tete, bec, r=.03), prisme(nez, PYZ, -X_NEZ, X_NEZ, .04)", "t2, cn = union(tete, bec, r=.03), prisme(nez, PYZ, -3, 3, 0); nz = lambda P: _i2r(np.abs(P[:, 0]) - X_NEZ, cn(P), np.interp(P[:, 1], [9.15, 9.6], [.04, .15]))              # aretes nettes en bas, tres adoucies sur le dessus [P]")
r("q = .045 * np.clip((Q[:, 1] - 8.30) / .12, 0, 1);", "q = .045 * np.clip((Q[:, 1] - 8.30) / .12, 0, 1) + .12 * np.clip((Q[:, 1] - 9.2) / .5, 0, 1);")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
