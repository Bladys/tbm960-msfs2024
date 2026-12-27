import sys
from PIL import Image, ImageDraw
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_cabine/reprise/img/"; s,n,w,*L=sys.argv[1:]; n=int(n); w=int(w); I=[]
for f in L: i=Image.open(f if "/" in f else D+f+".png").convert("RGB"); I.append((f.split("/")[-1],i.resize((w,int(i.height*w/i.width)),3)))
h=max(i.height for _,i in I)+16; r=(len(I)+n-1)//n; S=Image.new("RGB",(n*w,r*h),"white"); d=ImageDraw.Draw(S)
for k,(f,i) in enumerate(I): S.paste(i,(k%n*w,k//n*h+16)); d.text((k%n*w+3,k//n*h+2),f,fill=0)
S.save(D+s+".jpg",quality=90)
