f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


change('trous=[leger(KI, F.dans(KI, "R2", J), .005, 3.8), T.decale(v, .006)]', 'trous=[T.serre(T.propre(T.direct(F.dans(KI, "R2", J))), 3.8, 5.0), T.decale(v, .006)]')
change('(leger(k, c, .045, 5.0, plan=.035), [(-.31, -.90)] + CADRE_H[3:], [GRIS] * 3 + ["gris_boitier"])', '(leger(k, c, .045, 5.0, plan=.026), [(-.31, -.90)] + CADRE_H[3:], [GRIS] * 3 + ["gris_boitier"])')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
