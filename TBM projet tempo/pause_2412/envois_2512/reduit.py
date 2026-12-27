"""reduit.py sortie.jpg colonnes largeur image1 image2 ... : planche de controle avec le nom de chaque image"""
import sys,os
from PIL import Image,ImageDraw
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[]
for p in sys.argv[4:]:
    try:
        a=Image.open(p).convert('RGB'); a.thumbnail((w,w)); d=ImageDraw.Draw(a); d.rectangle((0,0,8+7*len(p[-60:]),14),fill=(0,0,0)); d.text((3,2),p[-60:],fill=(255,255,0)); I.append(a)
    except Exception as e: print('illisible',p,e)
R=[I[i:i+c] for i in range(0,len(I),c)]; H=[max(x.height for x in r) for r in R]; S=Image.new('RGB',(c*w,sum(H)),(20,20,20)); y=0
for r,h in zip(R,H):
    for i,x in enumerate(r): S.paste(x,(i*w,y))
    y+=h
S.save(o,quality=88); print(o,S.size)
