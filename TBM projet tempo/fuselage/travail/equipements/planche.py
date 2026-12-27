# Assemble des images en planche : planche.py sortie.jpg largeur colonnes fichier...
import sys, os
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
sortie, larg, col = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fs = sys.argv[4:]
ims=[]
for f in fs:
    p=f.split('@'); im=Image.open(p[0]).convert('RGB')
    if len(p)>1:
        x0,y0,x1,y1=[float(v) for v in p[1].split(',')]
        W,H=im.size
        if x1<=1.001: x0,x1,y0,y1=x0*W,x1*W,y0*H,y1*H
        im=im.crop((int(x0),int(y0),int(x1),int(y1)))
    w=larg//col; h=int(im.height*w/im.width)
    im=im.resize((w,h),Image.LANCZOS)
    d=ImageDraw.Draw(im); d.rectangle((0,0,8*len(os.path.basename(f))+4,14),fill=(0,0,0)); d.text((2,1),os.path.basename(f),fill=(255,255,0))
    ims.append(im)
lignes=[ims[i:i+col] for i in range(0,len(ims),col)]
H=sum(max(i.height for i in l) for l in lignes)
S=Image.new('RGB',(larg,H),(40,40,40)); y=0
for l in lignes:
    x=0
    for i in l: S.paste(i,(x,y)); x+=larg//col
    y+=max(i.height for i in l)
S.save(sortie,quality=88); print(S.size)
