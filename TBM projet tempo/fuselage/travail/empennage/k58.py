# k58.py : zooms quadrillés du joint du bout de cône : N2PD de derrière et de profil (px d'origine)
from PIL import Image, ImageDraw
import numpy as np, sys
D="../../recherche/empennage/photos/"
def zoom(f,b,z,g,pas):
    im=Image.open(D+f).convert("RGB"); q=im.crop(b).resize(((b[2]-b[0])*z,(b[3]-b[1])*z),Image.LANCZOS); a=np.asarray(q)/255.; q=Image.fromarray((255*np.clip(a**g,0,1)).astype(np.uint8)); d=ImageDraw.Draw(q)
    for x in range((b[0]//pas+1)*pas,b[2],pas): d.line([((x-b[0])*z,0),((x-b[0])*z,q.height)],fill=(255,255,0) if x%(5*pas)==0 else (150,150,0)); d.text(((x-b[0])*z+2,2),str(x),fill=(255,0,255))
    for y in range((b[1]//pas+1)*pas,b[3],pas): d.line([(0,(y-b[1])*z),(q.width,(y-b[1])*z)],fill=(255,255,0) if y%(5*pas)==0 else (150,150,0)); d.text((2,(y-b[1])*z+2),str(y),fill=(255,0,255))
    return q
L=[zoom("bl7c0508_orig.jpg",(3730,1630,3895,1740),11,.75,10),zoom("n2pd_4210_3840.jpg",(3380,1270,3500,1370),15,.7,10)]
o=Image.new("RGB",(max(i.width for i in L),sum(i.height+4 for i in L))); y=0
for i in L: o.paste(i,(0,y)); y+=i.height+4
o.save("ref/q4.jpg",quality=92); print(o.size)
