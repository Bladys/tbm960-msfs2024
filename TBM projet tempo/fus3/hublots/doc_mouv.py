f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/mouv_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read()


def change(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)


change("Son bord haut glisse alors vers le toit : presque pas de levee avant 7 deg, puis .65 in.", "Son bord haut glisse alors vers le toit : .10 in de levee a 7 deg, puis .65 in.")
change("jeu de .10 in au depart, dans le cadre (celui des joints de la tablette), puis .13 in et plus.", "jeu entre les maillages, controle tous les centiemes de course : .02 a .10 in tant que le panneau coulisse dans son cadre, puis .18 in et plus jusqu'aux assises.")
open(f, "w", encoding="utf-8", newline="").write(t); print("ok")
