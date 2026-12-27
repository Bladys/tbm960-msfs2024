p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("def _normales(o, f, M, vif=.022, angle=50):", "def _normales(o, f, M, vif=.022, angle=50, plat=True):")
r("les faces larges commandent, les petits pans prennent le degrade : grandes faces planes, aretes vives nettes.\"\"\"", "plat : les faces larges commandent, les petits pans prennent le degrade ; sinon moyenne par aires, pour les formes souples.\"\"\"")
r("A = np.repeat(A * (h * h + 1e-6), 3)", "A = np.repeat(A * (h * h + 1e-6) if plat else A, 3)")
r("outils=(), angle=50):", "outils=(), angle=50, plat=True):"); r("f, M, angle=angle)", "f, M, angle=angle, plat=plat)")
r("[((1.27, 1.41, .36), .26), ((-1.30, 1.38, .36), .26)]", "[((1.40, 1.46, .36), .28), ((-1.42, 1.46, .36), .28)]")
r("plaques=q, soin=soin, biais=[[1, k, 0], [0, 1 / 1.33, 0], [0, 0, 1]])", "plaques=q, soin=soin, biais=[[1, k, 0], [0, 1 / 1.33, 0], [0, 0, 1]], plat=False)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
