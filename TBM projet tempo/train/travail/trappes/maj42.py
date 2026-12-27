# -*- coding: utf-8 -*-
"""Mastic : bout arriere de la trainee effile, amorce avant arrondie."""
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=open(F,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r("for a, d in ((45.33, .44), (45.45, .66), (45.80, .90))]","for a, d in milieux(((45.33, .44), (45.45, .66), (45.80, .90)))]")
r("(58.0, .80, .31), (61.2, .66, .52)]","(58.0, .80, .31), (61.7, .60, .56)]")
open(F,"w",encoding="utf-8",newline="\n").write(s); print(len(s))
