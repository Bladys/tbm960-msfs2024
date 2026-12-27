import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src')
import numpy as np
import cotes_train as K
print("liaison",K.bout_liaison(-1),"v2",K.BIELLE_DIR_AV,"L",np.linalg.norm(K.BIELLE_DIR_AV-K.RELAIS_B))
print("bas arbre H",K.t(-7.2,25.05,-.75),"haut",K.t(-7.2,31.45,-.75),"manchon",K.t(3.56,33.2,-.58))
print("pedales",K.PEDALES_LOIN)
d=(K.RELAIS_B-K.BIELLE_DIR_AV); d/=np.linalg.norm(d); ax=np.array(K.dt(0,1,0)); print("inclinaison axe chape avant",np.degrees(np.arcsin(d@ax)))
for b in (-28,-20,0,20,28):
    M=K.etat(1,0,b,0); g=K.angle_leviers(b); v=(M["LEVIER_GALET_D"]@np.r_[K.BIELLE_DIR_AV,1])[:3]; w=(M["LEVIER_RELAIS"]@np.r_[K.RELAIS_B,1])[:3]; e=(w-v)/np.linalg.norm(w-v); print(b,round(g,1),"v2",np.round(v,2),"b",np.round(w,2),"tilt",round(float(np.degrees(np.arcsin(e@ax))),1),"tilt relais",round(float(np.degrees(np.arcsin(e[1]))),1))
