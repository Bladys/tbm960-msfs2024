import sys
from PIL import Image,ImageDraw
out=sys.argv[1]; W,H,n=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); L=[]
for spec in sys.argv[5:]:
    p,_,c=spec.partition('@'); im=Image.open(p).convert('RGB')
    if c:
        x,y,w,h=[int(v) for v in c.split(',')]; im=im.crop((x,y,x+w,y+h))
    s=min((W-6)/im.width,(H-24)/im.height); im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS); L.append((im,spec.replace('\\','/').split('/')[-1]))
o=Image.new('RGB',(W*n,H*((len(L)+n-1)//n)),(50,50,50)); d=ImageDraw.Draw(o)
for k,(im,t) in enumerate(L):
    x,y=(k%n)*W+3,(k//n)*H+20; o.paste(im,(x,y)); d.text((x,y-16),t,fill=(255,255,0))
o.save(out,quality=92); print(o.size)
