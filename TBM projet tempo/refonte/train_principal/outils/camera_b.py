# relance le calage de l'examen (camb3) et ecrit la camera complete dans train_principal/travail
import os, sys, numpy as np
os.chdir("H:/TBM 980/TBM 960/TBM projet tempo/refonte/trains_helice"); sys.path.insert(0, os.getcwd())
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_principal/outils/camb3_copie.py", encoding="utf-8").read())
R = rot(p[3:6]) @ B0
np.savez("H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_principal/travail/camera_b.npz", pos=p[:3], R=R, f=np.exp(p[6]), s=p[7])
print("pos", p[:3], "f", np.exp(p[6]), "s", p[7]); print(R)
