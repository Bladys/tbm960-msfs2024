"""refonte23 : reference de la came completee (oreille droite amincie)."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
a = "oreille droite mise à fleur du bord arrière [E]"; assert t.count(a) == 1
open(f, "w", encoding="utf-8", newline="\n").write(t.replace(a, "oreille droite mise à fleur du bord arrière et amincie [E]")); print("ok")
