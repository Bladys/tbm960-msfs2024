f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


change('verre(k, leger(k, T.decale(C, .22), .05, 5.0, plan=.035), D_TEINTE', 'verre(k, leger(k, T.decale(C, .22), .10, 7.0, plan=.10), D_TEINTE')
change('r = leger(k, c, .16, 9.0, plan=.16)', 'r = leger(k, c, .18, 9.0, plan=.18)')
change('[(.10, -.36), (.40, -2.06), (lr, fond + .15)]', '[(.10, -.36), (.42, -2.06), (lr, fond + .20)]')
change('c = _ci(.045, 4.6); p = anneau(KI, c, [(-.14, -.07)', 'c = _ci(.06, 5.0); p = anneau(KI, c, [(-.14, -.07)')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
