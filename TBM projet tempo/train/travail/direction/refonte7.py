"""refonte7 : marche des leviers bas parametree, oreille droite de la came a fleur du bord arriere, alesage du corps d'amortisseur."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80]); t = t.replace(a, b)
r("YBOUL, Z_BOUL, LM, EB = YA0 + .555, -.36, .742, .165                                            # boulon de serrage dans la gorge de l'arbre ; demi-largeur du moyeu ; demi-epaisseur des bouts [C]\n",
  "YBOUL, Z_BOUL, LM, EB = YA0 + .555, -.36, .742, .165                                            # boulon de serrage dans la gorge de l'arbre ; demi-largeur du moyeu ; demi-epaisseur des bouts [C]\nH_MARCHE = .20                                    # hauteur des rebords a la marche, au-dessus du bout plat [C]\n")
r("ye = min(YL + EB + .20, Y_REBORD)", "ye = min(YL + EB + H_MARCHE, Y_REBORD)")
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
