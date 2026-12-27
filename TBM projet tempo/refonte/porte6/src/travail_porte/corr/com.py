import sys, json, pickle, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; C=T+"refonte/porte6/src/travail_porte/corr/"; sys.path.insert(0,T+"refonte/porte6/src"); sys.dont_write_bytecode=True
import peau as K
def npz(f): D=np.load(C+f+".npz"); I=json.loads(str(D["info"])); return {o["nom"]:(D["P%d"%j],D["N%d"%j],D["m%d"%j],o) for j,o in enumerate(I)}
def monte(f="apres"):
    Q=np.load(T+"refonte/porte6/essai_montage/"+f+".npz"); return Q["P"]/.0254, Q["M"], json.loads(str(Q["meta"]))
