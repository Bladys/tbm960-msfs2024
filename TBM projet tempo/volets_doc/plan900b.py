import numpy as np
from PIL import Image, ImageDraw, ImageFont
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
B=Image.open(C+'src_guide900_p30.png').convert('L')
a=255-(np.clip((np.array(B).astype(float)-90)/165.,0,1)*255).astype(np.uint8); B=Image.fromarray(a); print(B.size)
f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
def crop(x0,y0,x1,y1,z,step=5):
    im=B.crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST).convert('RGB'); d=ImageDraw.Draw(im)
    for x in range((x0//step+1)*step,x1,step): d.line([((x-x0)*z,0),((x-x0)*z,im.height)],fill=(190,220,255)); d.text(((x-x0)*z+1,1),str(x),fill=(220,0,0),font=f)
    for y in range((y0//step+1)*step,y1,step): d.line([(0,(y-y0)*z),(im.width,(y-y0)*z)],fill=(190,220,255)); d.text((1,(y-y0)*z+1),str(y),fill=(220,0,0),font=f)
    return im
import sys
# trouver la rangee du bord de fuite pres de l emplanture droite
b=np.array(B)<128
for x in (575,600,650,700,727,760,800,850,880,900,950):
    ys=np.where(b[:,x])[0]; print(x,ys[(ys>250)&(ys<560)][:40])
def lig(i,y): 
    L=np.load(C+'lignes900.npy'); return L[i][0]+L[i][1]*y
cal=np.load(C+'cal900.npy')
ims=[crop(560,455,650,495,20),crop(690,455,780,485,20),crop(840,430,930,470,20),crop(235,455,325,485,20),crop(85,430,175,470,20),crop(370,455,460,495,20)]
W=1800; H=sum(i.height+10 for i in ims); o=Image.new('RGB',(W,H),'white'); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height+10
o.save('volets_doc/plan900.png'); print(o.size, cal)
