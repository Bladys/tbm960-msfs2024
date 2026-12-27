# trace.py coupes.npz sortie.jpg [indices]   -> dessine les coupes : horizontal = -a (vers l'arriere a droite) ou x ; couleurs par piece
import sys, numpy as np, colorsys
from PIL import Image, ImageDraw
z=np.load(sys.argv[1],allow_pickle=True); out=sys.argv[2]; I=[int(i) for i in sys.argv[3].split(",")] if len(sys.argv)>3 else range(len(z["cles"])); K=int(sys.argv[4]) if len(sys.argv)>4 else 900; ims=[]
for i in I:
    q=str(z["cles"][i]); ax,val,bo=q.split(":")[:3]; b=np.array([float(v) for v in bo.split(",")]).reshape(3,2); j=[k for k in range(3) if k!="xya".index(ax)]; S=z["s%d"%i]; N=z["n%d"%i]
    h,v=(j[1],j[0]) if ax=="y" else (0,1) if ax=="a" else (2,1); ih,iv=j.index(h),j.index(v); H=b[h]; V=b[v]; sgn=-1 if h==2 else 1; k=K/(H[1]-H[0]); im=Image.new("RGB",(K+330,int((V[1]-V[0])*k)+20),(255,255,255)); d=ImageDraw.Draw(im)
    X=lambda p:((H[1]-p[...,ih])*k if h==2 else (p[...,ih]-H[0])*k, (V[1]-p[...,iv])*k)
    for u in np.arange(np.ceil(H[0]),H[1]+.01): x=(H[1]-u)*k if h==2 else (u-H[0])*k; d.line([(x,0),(x,im.height)],fill=(225,225,225)); d.text((x+2,im.height-12),"%g"%u,fill=(120,120,120))
    for u in np.arange(np.ceil(V[0]),V[1]+.01): y=(V[1]-u)*k; d.line([(0,y),(K,y)],fill=(225,225,225)); d.text((2,y),"%g"%u,fill=(120,120,120))
    noms=sorted(set(N.tolist()))
    for m,n in enumerate(noms):
        c=tuple(int(255*w) for w in colorsys.hsv_to_rgb((m*.381966)%1,.95,.75)); s=S[N==n]; hx,vy=X(s)
        for (x0,x1),(y0,y1) in zip(hx,vy): d.line([(x0,y0),(x1,y1)],fill=c,width=2)
        d.text((K+6,14*m+18),n,fill=c)
    d.text((K+6,2),q,fill=(0,0,0)); ims.append(im)
W_=sum(i.width for i in ims[:2]) if len(ims)>1 else ims[0].width; R=[ims[i:i+2] for i in range(0,len(ims),2)]; I_=Image.new("RGB",(max(sum(i.width for i in r) for r in R),sum(max(i.height for i in r) for r in R)),(255,255,255)); y=0
for r in R:
    x=0
    for im in r: I_.paste(im,(x,y)); x+=im.width
    y+=max(i.height for i in r)
I_.save(out,quality=90); print(out,I_.size)
