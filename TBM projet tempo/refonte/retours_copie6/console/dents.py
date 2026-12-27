import numpy as np; from PIL import Image
P="refonte/retours_copie6/console/vues/can/p4"; z=np.load(P+"_id.npz"); Id=z["Id"]; N=z["noms"]; A=np.asarray(Image.open(P+"_alb.png").convert("RGB")).astype(int)
g=Id>=0; C=np.zeros(Id.shape,bool); C[g]=np.char.startswith(N[Id[g]].astype(str),"CKP_COQUE"); d=C&(A.sum(2)<250)
y,x=np.nonzero(d); print("pixels de coque noirs",len(y),"boite",x.min() if len(x) else 0,x.max() if len(x) else 0); e=(~C)&g&(A.sum(2)>400); print("clairs hors coque",e.sum())
for i in np.unique(Id[d])[:12]: print(N[i],(z["V"][i]/.0254).round(3).tolist())
