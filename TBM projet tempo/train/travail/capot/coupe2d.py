# coupe2d.py <x.npz> <sortie.png> axe valeur x0 x1 y0 y1 larg noms… : coupe exacte des maillages par un plan (axe 0 x, 1 y, 2 a), dessinee en 2D ; un nom finissant par * est un prefixe
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
Z=np.load(sys.argv[1]); ax=int(sys.argv[3]); val=float(sys.argv[4]); b=[float(q) for q in sys.argv[5:9]]; W=int(sys.argv[9]); N=sys.argv[10:]
o=[k for k in (0,1,2) if k!=ax]; 
if ax==0: o=[2,1]
if ax==1: o=[0,2]
sx=W/(b[1]-b[0]); H=int((b[3]-b[2])*sx); im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im); C=[(200,30,30),(20,90,200),(20,140,60),(170,90,0),(130,30,160),(0,140,150),(90,90,90),(220,120,160),(110,140,20),(40,40,40),(250,140,40),(80,60,220)]; k=0; leg=[]
for n,g,os_ in Z["noms"]:
    if not any(n==m or (m.endswith("*") and n.startswith(m[:-1])) for m in N): continue
    v=Z["v_"+n].astype(float); t=Z["t_"+n]; h=v[:,ax]-val-1e-6; T=h[t]; q=(T.min(1)<0)&(T.max(1)>0)
    if not q.any(): continue
    P=v[t[q]]; T=T[q]; c=C[k%len(C)]; k+=1; leg.append((n,c)); m=0
    for p,s in zip(P,T):
        I=[]
        for i,j in ((0,1),(1,2),(2,0)):
            if (s[i]<0)!=(s[j]<0): I.append(p[i]+(p[j]-p[i])*(s[i]/(s[i]-s[j])))
        if len(I)==2:
            A=[((w[o[0]]-b[0])*sx,(b[3]-w[o[1]])*sx) for w in I]; d.line([tuple(A[0]),tuple(A[1])],fill=c,width=2)
f=ImageFont.load_default(16)
for g in np.arange(np.ceil(b[0]),b[1]+.01,1): d.line([((g-b[0])*sx,H-8),((g-b[0])*sx,H)],fill=(0,0,0)); d.text(((g-b[0])*sx+2,H-20),"%g"%g,fill=(0,0,0),font=f)
for g in np.arange(np.ceil(b[2]),b[3]+.01,1): d.line([(0,(b[3]-g)*sx),(8,(b[3]-g)*sx)],fill=(0,0,0)); d.text((10,(b[3]-g)*sx-8),"%g"%g,fill=(0,0,0),font=f)
for i,(n,c) in enumerate(leg): d.text((W-230,6+i*17),n,fill=c,font=f)
im.save(sys.argv[2]); print(sys.argv[2],W,H,len(leg),"pieces")
