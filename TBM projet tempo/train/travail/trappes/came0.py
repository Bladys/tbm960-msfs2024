import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, pieces_train_trappes as T, cotes_train as K
y,av,ar=T.piste()
for a,b,c in zip(y[::4],av[::4],ar[::4]): print("CPT dy %.2f avant %.3f arriere %.3f"%(a,b,c))
o=np.array(K.ARBRE[1:]); 
for f in (92,93,94,95,96,98,100,102,104,106,108,108.5): print("CPT galet dans le bras a %.1f :"%f, np.round(K.profil_came(166)[int(round((f-92)*10))]-o,3) if False else "")
P=K.profil_came(12)-o; print("CPT", np.round(P,3).tolist())
