p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("j.v[k, 0] = (c * (b0 + d * (.5 + np.sign(u - b0 - d / 2) * np.clip(o, .02, .47))))[k];", "q = np.sign(u - b0 - d / 2); j.v[k, 0] = (c * (b0 + d * np.clip(.5 + .16 * c * np.sin(np.radians(3 * g + 40)) + q * o, .10 + .05 * q, .90 + .05 * q)))[k];")
r("((1.16, .95, -.25), .20), ((-1.16, .95, -.25), .20)]", "((1.16, .95, -.25), .20), ((-1.16, .95, -.25), .20), ((1.86, 1.0, -.28), .15), ((-1.86, 1.0, -.28), .15)]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
