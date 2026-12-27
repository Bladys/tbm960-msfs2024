import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, cotes_train as K, pieces_train_trappes as T
for c in (1,-1):
    M=np.linalg.inv(T.cadre(c,K.ARBRE[2],"DUV"))
    for a in (-68.2,-69.3,-70.4):
        print("PL c %+d a %.1f"%(c,a)," ".join("u%.1f:%s"%(u,(M@np.r_[T.pt(c,u,1.08,a),1])[:3].round(3)) for u in (.4,1.1,2.0,2.9,3.6)))
# relief : peau au bord libre contre charniere, a l'avant, au milieu et a l'arriere
for a in (-45.3,-55,-63,-70,-80):
    print("PL a",a,"peau charniere / u2 / u4 / bord libre",[round(float(T.y_peau(T.xch(a)-u,a)-T.y_peau(T.xch(a),a)),3) for u in (1,2,3,4,5.8)])
