P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read(); a, b = "3220 if haut else 3110", "3090 if haut else 3005"; assert t.count(a) == 1; open(P, "w", encoding="utf-8", newline="\n").write(t.replace(a, b)); print("maj71 ok")
