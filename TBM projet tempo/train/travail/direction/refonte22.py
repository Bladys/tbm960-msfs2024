"""refonte22 : petits taraudages de la bague de tete moins anguleux."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
a = 'C.append(objet(rond(y1 - .09, y1 + .05, .06, 5, "acier_phosphate")'; assert t.count(a) == 1
open(f, "w", encoding="utf-8", newline="\n").write(t.replace(a, 'C.append(objet(rond(y1 - .09, y1 + .05, .06, 7, "acier_phosphate")')); print("ok")
