import sys, numpy as np
sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"]
import pieces_train_trappes as M, cotes_train as K
from peau_ventre import y_peau
print("AXE CH", [(round(a,2),round(b,2)) for a,b in M.CH], "l", [round(a-b,3) for a,b in M.CH])
for a in (-45.05,-46,-47.5,-55,-62,-64,-66,-70,-75,-80,-82.2,-83,-84,-85.27,-85.5,-85.87,-87.3):
    r=[]
    for c in (1,-1):
        o,d=M.axe(c,a); r.append((o[0]-c*M.xch(a), y_peau(c*M.xch(a),a)-o[1]))
    print("AXE a %.2f : x axe - x charniere %.3f / %.3f ; peau au-dessus de l'axe %.3f / %.3f"%(a,r[0][0],r[1][0],r[0][1],r[1][1]))
