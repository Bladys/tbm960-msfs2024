S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"
t = open(S, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (a[:90], t.count(a)); t = t.replace(a, b)


rem('P = [(h - .02, 0), (h - .02, .50), (h + .025, .49), (h + .05, .31), (h + .09, .265), (ya - .60, .265), (ya - .24, .213), (ya + .235, .210)', 'P = [(h - .02, 0), (h - .02, .48), (h + .008, .47), (h + .014, .30), (h + .045, .265), (ya - .53, .265), (ya - .195, .213), (ya + .235, .210)')
rem('C.append(objet(rond(y1 - .40, y1 + .05, .125, 10, "acier_phosphate")', 'C.append(objet(rond(y1 - .40, y1 + .05, .125, 9, "acier_phosphate")'); rem('(r + .06, .19), (r + .06, 0)], 12, "train_blanc"', '(r + .06, .19), (r + .06, 0)], 10, "train_blanc"'); rem('.06, 6, "acier_phosphate").T(K.T2H @ vert(x, z)), "c"))', '.06, 5, "acier_phosphate").T(K.T2H @ vert(x, z)), "c"))')
rem('(h - .60, .333), (h - .60, 0)], 20, "train_blanc"', '(h - .60, .333), (h - .60, 0)], 18, "train_blanc"'); rem('(h, 0)], 8, fin, seuil=75)', '(h, 0)], 7, fin, seuil=75)')
rem('"g", 1360, pas=.042, vif=.03)', '"g", 1330, pas=.042, vif=.03)'); rem('"DIR_CAME", 1920, pas=.042)', '"DIR_CAME", 1880, pas=.042)')
open(S, "w", encoding="utf-8", newline="\n").write(t); print(len(t.splitlines()))
