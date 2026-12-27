# zq2.py : agrandissements de photo repérés au pixel natif : zq2.py vue,x0,y0,x1,y1[,g] ... -> ref/q5.jpg (2 par rang)
import sys
from k39 import SRC
from PIL import Image, ImageDraw
L=[]
for t in sys.argv[1:]:
    t=t.split(","); v=t[0]; x0,y0,x1,y1=map(float,t[1:5]); g=float(t[5]) if len(t)>5 else .6; I=Image.open("../../recherche/empennage/photos/"+SRC[v]).convert("RGB"); w=940; s=w/(x1-x0); h=int((y1-y0)*s)
    im=I.transform((w,h),Image.EXTENT,(x0,y0,x1,y1),Image.BICUBIC).point(lambda t:int(255*(t/255)**g)); d=ImageDraw.Draw(im)
    p=5 if x1-x0<70 else 10
    for u in range(int(x0//p+1)*p,int(x1)+1,p): X=(u-x0)*s; d.line([(X,0),(X,6)],fill=(255,0,0)); d.text((X+2,2),str(u),fill=(255,0,0))
    for u in range(int(y0//p+1)*p,int(y1)+1,p): Y=(u-y0)*s; d.line([(0,Y),(6,Y)],fill=(0,255,0)); d.text((8,Y-5),str(u),fill=(0,255,0))
    d.text((60,20),v,fill=(255,0,255)); L.append(im)
R=[L[i:i+2] for i in range(0,len(L),2)]; o=Image.new("RGB",(1886,sum(max(i.height for i in r)+6 for r in R))); y=0
for r in R:
    for k,i in enumerate(r): o.paste(i,(k*946,y))
    y+=max(i.height for i in r)+6
o.save("ref/q5.jpg",quality=92); print(o.size)
