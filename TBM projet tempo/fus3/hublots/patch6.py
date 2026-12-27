f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


change("(-.17, -1.52), (-.04, -1.64), (.02, -2.09)]      # levre et gradins, de la glace exterieure au dos de la vitre teintee", "(-.17, -1.52), (-.04, -1.64), (.17, -2.09)]      # levre et gradins, de la glace exterieure au dos de la vitre teintee ; le dernier s'evase sous le bord du conge : filet sombre autour de la vitre")
change("il recouvre le bord de la vitre teintee (e = .09), le bord vu de la cabine est donc le sien, lisse", "il recouvre le bord de la vitre teintee (e = .22), le bord vu de la cabine est donc le sien, lisse")
change("verre(k, leger(k, T.decale(C, .09), .05, 5.0, plan=.035), D_TEINTE,", "verre(k, leger(k, T.decale(C, .22), .05, 5.0, plan=.035), D_TEINTE,")
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
