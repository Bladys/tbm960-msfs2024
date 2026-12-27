P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


r("[cercle(*TROU, .120, 12)]", "[cercle(*TROU, .30, 12)]")
r("        z = np.linspace(.30, .02, 561); f = champ_bas()[0](np.c_[np.full(561, TROU[0] + R_TROU + .03), np.full(561, TROU[1]), z]); z = float(z[(f < 0).argmax()]); T.append(", "        z = WC + AME; T.append(")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj78 ok")
