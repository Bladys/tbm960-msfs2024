import numpy as np
from PIL import Image, ImageDraw, ImageFont
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
B=Image.open(C+'src_guide900_p31.png').convert('L')
a=255-(np.clip((np.array(B).astype(float)-90)/165.,0,1)*255).astype(np.uint8); B=Image.fromarray(a)
f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
def crop(x0,y0,x1,y1,z,out,step=5):
    im=B.crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST).convert('RGB'); d=ImageDraw.Draw(im)
    for x in range((x0//step+1)*step,x1,step): d.line([((x-x0)*z,0),((x-x0)*z,im.height)],fill=(190,220,255)); d.text(((x-x0)*z+1,1),str(x),fill=(220,0,0),font=f)
    for y in range((y0//step+1)*step,y1,step): d.line([(0,(y-y0)*z),(im.width,(y-y0)*z)],fill=(190,220,255)); d.text((1,(y-y0)*z+1),str(y),fill=(220,0,0),font=f)
    return im
ims=[crop(115,730,205,775,20,None),crop(255,725,345,765,20,None),crop(420,705,510,745,20,None)]
W=max(i.width for i in ims); H=sum(i.height for i in ims)+20
o=Image.new('RGB',(W,H),'white'); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height+10
o.save('volets_doc/front900.png'); print(o.size)
