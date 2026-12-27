p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("joint_genou(-.613, .540, -.722, .490, .2) + joint_genou(-.144, .540, -.076, .490, 1.1)", "joint_genou(-.617, .540, -.722, .490, .2) + joint_genou(-.140, .540, -.076, .490, 1.1)")
r("d = np.where(o, -.013 * c * _onde(j.v, 6.0, g)", "d = np.where(o, -.010 * c * _onde(j.v, 6.0, g)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
