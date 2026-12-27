"""refonte10 : hauteurs du socle et des yeux de l'amortisseur tirees des pieces (bride, came), plus de K.AMORT."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r('    x, ya, z = K.AMORT["fixe"]; y = Y_BRIDE + .012; C = enveloppe(', '    x, _, z = K.AMORT["fixe"]; ya = Y_BRIDE + 1.40; y = Y_BRIDE + .012; C = enveloppe(')
r('a[1] += .11; m[1] = K.DIR_CAME["y"][1]', 'a[1] = Y_BRIDE + 1.51; m[1] = K.DIR_CAME["y"][1]')
r('"""Centres des deux yeux : en haut de la portee de l\'axe fixe, en bas de la partie polie du doigt ; l\'amortisseur monte donc un peu vers le doigt [E]."""', '"""Centres des deux yeux : en haut de la portee de l\'axe fixe, en bas de la partie polie du doigt ; l\'amortisseur monte donc de 4,5 degres vers le doigt [E]."""')
open(f, "w", encoding="utf-8", newline="\n").write(t)
f = "essai.py"; t = open(f, encoding="utf-8").read(); r("K.AMORT = dict(K.AMORT, fixe=(1.77, 30.55, 1.94), mobile=(-1.28, 30.55, .23))", "K.AMORT = dict(K.AMORT, fixe=(1.77, 30.66, 1.94), mobile=(-1.25, 31.01, .26))"); open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
