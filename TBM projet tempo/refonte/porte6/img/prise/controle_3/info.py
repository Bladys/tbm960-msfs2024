import pickle,sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); sys.dont_write_bytecode=True
import peau as K
for f in ("porte.pkl","meca.pkl"):
    R=pickle.load(open(f,"rb"))
    for n,o in sorted(R.items()): print(n,o["g"],o["par"],len(o["tv"]), o["v"].min(0).round(1), o["v"].max(0).round(1))
for nm in ("vitre_porte",):
    v=K.verre(nm); c=K.C(nm); print("verre L",v.longueur_mm,"C L",c.longueur_mm)
    for l in np.linspace(0,c.longueur_mm,25)[:-1]: print(round(l), c.a([l])[0].round(2), c.p([l])[0].round(2))
