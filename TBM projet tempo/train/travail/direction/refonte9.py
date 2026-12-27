f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("(h * .7, d * .85), (h, 0)], 7, fin, seuil=75)", "(h * .7, d * .85), (h, 0)], 6, fin, seuil=75)")
r("(.04, .105), (.058, .075), (.058, 0)], 9, \"train_blanc\").T(ray(z, a))", "(.04, .105), (.058, .075), (.058, 0)], 8, \"train_blanc\").T(ray(z, a))")
r('"DIR_SUPPORT_RELAIS", 660, "soute_blanc"', '"DIR_SUPPORT_RELAIS", 740, "soute_blanc"')
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
