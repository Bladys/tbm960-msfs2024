"""refonte13 : allege le support du relais (coins noyes dans la semelle ramenes a un point), garde l'arrondi des oreilles."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("enveloppe([(zi, x - 1.10, .02), (zi, x + b, .02), (z, x, .52), (z, x - 1.02, .10)], 14)", "enveloppe([(zi, x - 1.12, 0), (zi, x + b, 0), (z, x, .52), (z, x - 1.02, .10)], 16)")
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
