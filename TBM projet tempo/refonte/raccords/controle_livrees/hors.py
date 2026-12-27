import numpy as np
exec(open("diff_liv.py",encoding="utf-8").read().split("for pl in sys.argv[1:]:")[0])
import sys
d=np.load('travail/FUSELAGE_AR_ALBD.npz'); p=d['pos']; idx=d['idx']
box=(p[:,0]>13)&(p[:,0]<31.5)&(p[:,1]>-27)&(p[:,1]<-11)&(p[:,2]>-222)&(p[:,2]<-188)
n=4096
L=A.complet(modules=("TBM960_FUSELAGE","TBM960_PORTES","TBM960_CABINE"),sans=(),garde=lambda m,k,ma,al: al=="TBM960_FUSELAGE_AR_ALBD.png")
# centres de texel (regle de l'outil) : distance des texels "hors boite" a un texel d'un triangle de la boite
c=L.P.mean(1); inb=(c[:,0]>13)&(c[:,0]<31.5)&(c[:,1]>-27)&(c[:,1]<-11)&(c[:,2]>-222)&(c[:,2]<-188)
B=raster(L.UV[inb],n)>=0
from PIL import ImageFilter
acc=[]
ys,xs=np.divmod(idx[~box],n)
for r in (1,2,4,8):
    D=np.asarray(Image.fromarray((B*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*r+1)))>0
    print("a moins de",r,"texels d'un triangle de la boite :",int(D[ys,xs].sum()),"sur",len(ys))
