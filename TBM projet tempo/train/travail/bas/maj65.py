P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# dessous du compas superieur : epaisseur constante jusqu'au pied (silhouettes des photos de face et de cote), conge plus large contre l'oreille
r("E_HAUT = ([.30, .30, .29, .285, .28, .28], [.33, .35, .435, .445, .445, .445]) ", "E_HAUT = ([.30, .30, .29, .285, .28, .28], [.45, .46, .465, .45, .445, .44]) ")
# levre avant du compas inferieur, a peine plus haute au milieu du bras (flanc deplie de la photo de cote)
r("E_BAS = ([.42, .42, .415, .415, .42, .44], ", "E_BAS = ([.42, .42, .43, .44, .435, .44], ")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj65 ok")
