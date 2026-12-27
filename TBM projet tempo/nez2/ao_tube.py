import sys
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,S+"nez2/src")
import numpy as np, cotes_train as K
from PIL import Image
Image.MAX_IMAGE_PIXELS=None; T=S+"nez2/travail/"
f=np.asarray(Image.open(T+"train_finition.png").convert("RGB"))[...,0]; num=np.round((f.astype(np.float32)-.5)/2).astype(int)-1; O=open(T+"finitions_ordre.txt",encoding="utf-8").read().split("\n"); i=O.index("chrome")
p=np.load(T+"train_position.npy")[::-1]; a=np.asarray(Image.open(S+"final/v4/travail/train_ao.png").convert("L")); b=np.asarray(Image.open(T+"train_ao.png").convert("L"))
m=(num==i)&(p.min(2)>-99); P=np.stack([p[...,0],p[...,2],-p[...,1]],-1)[m][::40]; Q=np.array([K.h(*q) for q in P]).reshape(-1,3); A,B=a[m][::40],b[m][::40]; print(m.sum(),Q.min(0),Q.max(0))
tube=np.hypot(Q[:,0],Q[:,2])<1.75
for y in range(6,24):
    q=tube&(Q[:,1]>=y)&(Q[:,1]<y+1)
    if q.sum()>5: print("Y",y,q.sum(),"avant",A[q].mean().round(),"apres",B[q].mean().round(), "min/max apres",B[q].min(),B[q].max())
