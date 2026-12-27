# contour bas du coude : enveloppe du modele projetee sur F-HEGM (retournee) et F-HAHF, avec la place (q, v) qui la donne ; crops agrandis avec le contour trace
import sys, io, contextlib, math
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import numpy as np
from PIL import Image, ImageDraw
E=sys.argv[2]; J=__import__("json").load(open(E+"/photos_saumon.json",encoding="utf-8"))["cameras"]
def cam_(c):
    R,P,f,W,H=np.array(c["R"]),np.array(c["pos"]),c["f"],c["w"],c["h"]
    def g(X): q=(X-P)@R.T; return np.stack([W/2+f*q[...,0]/q[...,2], H/2+f*q[...,1]/q[...,2]],-1), f/q[...,2]
    return g
q=np.arange(234,256.01,.1); t=np.linspace(-1,1,401); Q,TT=np.meshgrid(q,t,indexing="ij"); X=brut(Q,TT)
for photo,cle,cadre,zoom,sortie in ((sys.argv[3],"hegm",(2900,1900,1700,760),1.0,sys.argv[5]+"/ds_hegm.png"),(sys.argv[4],"hahf651",(2700,1130,420,200),4.0,sys.argv[5]+"/ds_hahf.png")):
    g=cam_(J[cle]); u,z=g(X); x0,y0,w,h=cadre; im=Image.open(photo).convert("RGB").crop((x0,y0,x0+w,y0+h)).resize((int(w*zoom),int(h*zoom)),Image.LANCZOS); d=ImageDraw.Draw(im); print("=====",cle)
    pas=20 if cle=="hegm" else 4; env=[]
    for xc in np.arange(x0,x0+w,pas):
        m=np.abs(u[...,0]-xc)<pas/2
        if not m.any(): continue
        y=np.where(m,u[...,1],-1e9); i=np.unravel_index(np.argmax(y),y.shape); env.append((xc,y[i],Q[i],TT[i],z[i]))
    d.line([((a-x0)*zoom,(b-y0)*zoom) for a,b,*_ in env],fill=(255,0,0),width=1)
    for qq,c in ((242,(0,255,0)),(244,(0,255,0)),(246,(0,255,0)),(248,(0,255,0)),(250,(0,255,0))):
        i=int(round((qq-234)/.1)); P=u[i]; d.line([tuple(((p-[x0,y0])*zoom)) for p in P[200:]],fill=(0,180,0),width=1); d.text(tuple((P[-1]-[x0,y0])*zoom),str(qq),fill=(255,0,255))
    d.line([tuple((p-[x0,y0])*zoom) for p in u[:,-1]],fill=(255,0,255),width=1); im.save(sortie)
    print([(int(a),round(float(b),1),round(float(c),1),round(float(e),2),round(float(f),1)) for a,b,c,e,f in env][::(3 if cle=="hegm" else 4)])
