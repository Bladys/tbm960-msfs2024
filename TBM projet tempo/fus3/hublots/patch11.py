f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


change('verre(k, leger(k, T.decale(C, .22), .10, 7.0, plan=.10), D_TEINTE', 'verre(k, leger(k, T.decale(C, .22), .05, 5.0, plan=.035), D_TEINTE')
change('E_CONGE, D_CONGE = .03, D_TEINTE - .015           # depart du conge : il recouvre le bord de la vitre teintee (e = .22), le bord vu de la cabine est donc le sien, lisse', 'E_CONGE, D_CONGE = .03, D_TEINTE - .055           # depart du conge : il recouvre le bord de la vitre teintee (e = .22, corde a moins de .05 in de la surface), le bord vu de la cabine est donc le sien, lisse')
change('k.point((C - v - .10 * W)[::3], -.34), k.point((C + (l - .02)[:, None] * W)[::3], fond + .03)', 'k.point((C - v - .08 * W)[::4], -.34), k.point((C + (l - .02)[:, None] * W)[::4], fond + .05)')
change('# dos, un point sur trois', '# dos, un point sur quatre')
change('T.longueur(C[::3]), np.array([600, 603.0])', 'T.longueur(C[::4]), np.array([600, 603.0])')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
