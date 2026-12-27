# k103.py : vue de dessus du 960 (guide p.6, image p06_2), plan horizontal redresse ; morceaux agrandis gradues en pixels natifs redresses (X le long de l'envergure, Y vers l'arriere)
import numpy as np, sys
from PIL import Image, ImageDraw
I=Image.open("../../recherche/empennage/g960/p06_2.png").convert("RGB")
u=np.array([.9464,-.3229]); u/=np.linalg.norm(u); v=np.array([-u[1],u[0]]); O=np.array([712.5,792.7])
nat=lambda X,Y: O+np.multiply.outer(np.asarray(X,float),u)+np.multiply.outer(np.asarray(Y,float),v)
def bout(x0,y0,x1,y1,s,g=.8):
    W,H=int((x1-x0)*s),int((y1-y0)*s); o=O+u*x0+v*y0; im=I.transform((W,H),Image.AFFINE,(u[0]/s,v[0]/s,o[0],u[1]/s,v[1]/s,o[1]),Image.BICUBIC).point(lambda t:int(255*(t/255)**g)); d=ImageDraw.Draw(im)
    for k in range(int(np.ceil(x0/5)*5),int(x1)+1,5): d.line([((k-x0)*s,0),((k-x0)*s,10 if k%10 else 18)],fill=(255,0,0),width=2); k%10 or d.text(((k-x0)*s+4,2),str(k),fill=(255,0,0))
    for k in range(int(np.ceil(y0/5)*5),int(y1)+1,5): d.line([(0,(k-y0)*s),(10 if k%10 else 18,(k-y0)*s)],fill=(0,255,0),width=2); k%10 or d.text((4,(k-y0)*s+2),str(k),fill=(0,255,0))
    return im
if __name__=="__main__":
    L=[bout(8,38,48,108,14),bout(352,26,392,96,14),bout(170,0,230,122,8)]
    w=sum(i.width for i in L)+12; h=max(i.height for i in L); q=Image.new("RGB",(w,h)); x=0
    for i in L: q.paste(i,(x,0)); x+=i.width+6
    q.save("ref/q5.jpg",quality=93); print(q.size)
