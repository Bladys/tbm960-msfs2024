# k126.py : le capot de bielles sur les 960 de l'avant (F-HAHF, N330KT, N961PG, N960DH), photo seule, repère au pixel natif -> ref/q5.jpg
import json, numpy as np
from PIL import Image, ImageDraw
from sansblender import E
from cam45 import tourne
Image.MAX_IMAGE_PIXELS=None
C=json.load(open("../../src/photos_fus.json"))["cameras"]; D="../../recherche/empennage/photos/"
def cam2(n):
    c=C[n]; R=np.array(c["R"]); pos=np.array(c["pos"]); f=c["f"]; k=c.get("k1",0); w,h=c["w"],c["h"]
    def px(P):
        X=(np.atleast_2d(np.asarray(P,float))-pos)@R.T; u=X[:,:2]/X[:,2:]; r2=(u**2).sum(1,keepdims=True); return np.array([w/2,h/2])+f*u*(1+k*r2)
    return px
L=[]
for n,ph,s in (("fhahf554","ebace23_554_960.jpg",1),("n330kt","N330KT_960.jpg",1),("n961pg","N961PG_960.jpg",-1),("n960dh","N960DH_960.jpg",1),("fhahf651","ebace23_651_960.jpg",1)):
    I=Image.open(D+ph).convert("RGB"); px=cam2(n); Q=np.array([[s*x,float(E.y_plan(x,a,-1))-d,a] for x in (39,45) for a in (-384,-394) for d in (0,1.6)]); u=px(tourne(Q,-10.)); m=u.mean(0); w=max(np.ptp(u[:,0])*1.7,60); W=930; z=W/w; H=int(W*.5); b=(m[0]-w/2,m[1]-w/4,m[0]+w/2,m[1]+w/4); a=np.asarray(I.transform((W,H),Image.EXTENT,b,Image.BICUBIC)).astype(float); lo,hi=np.percentile(a,[1,99]); im=Image.fromarray((255*np.clip((a-lo)/(hi-lo),0,1)**.8).astype(np.uint8)); d=ImageDraw.Draw(im); p=10
    for t in range(int(b[0]//p+1)*p,int(b[2])+1,p): d.line([((t-b[0])*z,0),((t-b[0])*z,8)],fill=(255,0,0),width=2); d.text(((t-b[0])*z+3,2),str(t),fill=(255,0,0))
    for t in range(int(b[1]//p+1)*p,int(b[3])+1,p): d.line([(0,(t-b[1])*z),(8,(t-b[1])*z)],fill=(0,220,0),width=2); d.text((10,(t-b[1])*z-5),str(t),fill=(0,220,0))
    d.text((60,20),n,fill=(255,0,255)); L.append(im)
o=Image.new("RGB",(930*2+6,(L[0].height+6)*3))
for i,im in enumerate(L): o.paste(im,((i%2)*936,(i//2)*(im.height+6)))
o.save("ref/q5.jpg",quality=92); print(o.size)
