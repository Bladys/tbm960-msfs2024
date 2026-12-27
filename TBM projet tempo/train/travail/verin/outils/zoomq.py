# decoupe des vues des attaches avec regle en pixels de la vue (950 x 712)
import sys
from PIL import Image, ImageDraw, ImageFont
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
F=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13)
O=dict(q1=(0,0),q2=(950,0),q3=(0,712),q4=(950,712))
def zoom(s,q,x0,y0,x1,y1,z=6):
    im=Image.open(W+"bas/mount_%s.jpg"%s).convert("RGB"); ox,oy=O[q]; c=im.crop((ox+x0,oy+y0,ox+x1,oy+y1)).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.BICUBIC); d=ImageDraw.Draw(c)
    for t in range((x0//10)*10,x1+1,10):
        if t<x0: continue
        X=(t-x0)*z; d.line([(X,0),(X,c.height)],fill=(0,170,170) if t%50 else (255,80,255),width=1); d.text((X+2,1),str(t),fill=(255,255,0),font=F)
    for t in range((y0//10)*10,y1+1,10):
        if t<y0: continue
        Y=(t-y0)*z; d.line([(0,Y),(c.width,Y)],fill=(0,170,170) if t%50 else (255,80,255),width=1); d.text((1,Y+1),str(t),fill=(255,255,0),font=F)
    return c
def planche(nom,L,larg=1800):
    ims=[zoom(*a) for a in L]; x=y=h=0; pos=[]
    for i in ims:
        if x+i.width>larg and x: x=0; y+=h+6; h=0
        pos.append((x,y)); x+=i.width+6; h=max(h,i.height)
    P=Image.new("RGB",(larg,y+h)); 
    for i,p in zip(ims,pos): P.paste(i,p)
    P.save(W+"train/travail/verin/ref/"+nom+".jpg",quality=92); print(nom,P.size)
if __name__=="__main__":
    planche("z_lh1",[("lh","q1",250,390,410,460,5.5),("lh","q1",60,535,140,580,6),("lh","q1",790,45,870,110,5),("lh","q1",600,375,770,485,6)])
    planche("z_lh2",[("lh","q2",40,90,110,150,6),("lh","q2",150,440,400,550,5.5),("lh","q2",690,320,850,490,5)])
    planche("z_lh3",[("lh","q3",35,270,300,410,5.5),("lh","q3",20,460,90,515,6),("lh","q3",840,490,920,545,6),("lh","q3",540,145,750,260,5.5)])
    planche("z_lh4",[("lh","q4",190,120,380,235,6),("lh","q4",10,400,70,440,6),("lh","q4",860,500,940,570,6),("lh","q4",560,310,730,410,6)])
