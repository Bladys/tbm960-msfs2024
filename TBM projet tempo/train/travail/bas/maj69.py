P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


r("(g(u1) + .05, u1 - .04), (g(u1) + .05, u1), (g(u1), u1)]", "(g(u1) + .10, u1 - .04), (g(u1) + .10, u1), (g(u1), u1)]")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj69 ok")
