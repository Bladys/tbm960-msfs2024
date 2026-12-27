p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
r("angle_limit=math.radians(1.0)", "angle_limit=math.radians(2.5)")
r("foret([(Y1F - .07, 0), (Y1F - .07, 1.335), (Y1F - .035, 1.335), (Y1F + .30, 1.67), (Y1F + .30, 0)], AXEY, 44),", "foret([(Y1F - .07, 0), (Y1F - .07, 1.335), (Y1F - .035, 1.335), (Y1F + .30, 1.67), (Y1F + .30, 0)], AXEY, 36),")
r('4500)], "BAS_FOURCHE"', '4440)], "BAS_FOURCHE"')
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
