p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
r("a, b = sorted((c * (x0 + .03), c * (x1 + .02)))                              # arriere dans le prolongement de l'oreille", "a, b = sorted((c * (x0 + .03), c * (x1 - .03)))                              # arriere dans le prolongement de l'oreille ; le gousset reste en retrait de la ceinture")
r("(.094, .835, .20, (0, -.913, -.404)), (.025, .95, .145, (0, -.695, -.716)),", "(.085, .845, .195, (0, -.913, -.404)), (-.010, .970, .137, (0, -.695, -.716)),")
r("(-.004, 1.06, .065, (-.3, -.62, -.72)), (-.030, 1.20, -.07, (-1, -.1, -.1))", "(-.018, 1.07, .050, (-.75, -.45, -.48)), (-.030, 1.20, -.07, (-1, -.1, -.1))")
s = s.replace('"teflon", .05, None, 13)', '"teflon", .05, None, 10)')
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
