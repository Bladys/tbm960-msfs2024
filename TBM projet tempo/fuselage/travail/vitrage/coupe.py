"""coupe.py geometrie.npz sortie.png axe(a|x|y) u0 u1 v0 v1 zoom valeurs... : coupes par un plan ; axe a : (x,y) ; axe x : (a,y) ; axe y : (x,a)"""
import sys, numpy as np
from PIL import Image, ImageDraw
A=sys.argv[1:]; O=np.load(A[0]); ax=A[2]; u0,u1,v0,v1,Z=map(float,A[3:8]); VS=[float(t) for t in A[8:]]; k,iu,iv={"a":(2,0,1),"x":(0,2,1),"y":(1,0,2)}[ax]
PAL=[(220,40,40),(30,110,230),(20,150,60),(200,120,0),(140,40,190),(0,150,160),(120,120,120),(90,60,20),(230,80,170),(60,60,60)]; COL={}
W_,H_=int((u1-u0)*Z),int((v1-v0)*Z); nc=min(3,len(VS)); nl=(len(VS)+nc-1)//nc; im=Image.new("RGB",(W_*nc,H_*nl),"white"); d=ImageDraw.Draw(im)
for w,a in enumerate(VS):
    ox,oy=(w%nc)*W_,(w//nc)*H_; f=lambda p:(ox+(p[0]-u0)*Z,oy+(v1-p[1])*Z); d.rectangle([ox,oy,ox+W_-1,oy+H_-1],outline=(0,0,0))
    for x in range(int(u0),int(u1)+1): d.line([f((x,v0)),f((x,v1))],fill=(232,232,232)); d.text((f((x,v0))[0]+2,oy+H_-13),str(x),fill=(150,150,150))
    for y in range(int(v0),int(v1)+1): d.line([f((u0,y)),f((u1,y))],fill=(232,232,232)); d.text((ox+2,f((u0,y))[1]),str(y),fill=(150,150,150))
    d.text((ox+24,oy+6),"%s = %.1f"%(ax,a),fill=(0,0,0)); vus=[]
    for n in O.files:
        T=O[n]; S=T[:,:,k]-a; m=(S.min(1)<0)&(S.max(1)>=0); ok=False
        for p,q in zip(T[m][:,:,[iu,iv]],S[m]):
            L=[p[i]+(p[(i+1)%3]-p[i])*(q[i]/(q[i]-q[(i+1)%3])) for i in range(3) if (q[i]<0)!=(q[(i+1)%3]<0)]
            if len(L)!=2 or max(L[0][0],L[1][0])<u0 or min(L[0][0],L[1][0])>u1 or max(L[0][1],L[1][1])<v0 or min(L[0][1],L[1][1])>v1: continue
            COL.setdefault(n,PAL[len(COL)%len(PAL)]); ok=True; d.line([f((min(max(z[0],u0),u1),min(max(z[1],v0),v1))) for z in L],fill=COL[n],width=2)
        if ok: vus.append(n)
    for i,n in enumerate(vus): d.text((ox+90,oy+6+12*i),n,fill=COL[n])
im.save(A[1]); print(im.size)
