# rec.py fichier sortie largeur gamma zone[;zone] : recadrages agrandis d'une photo
import sys; from PIL import Image, ImageDraw; import numpy as np
Image.MAX_IMAGE_PIXELS=None
f,o,L,g=sys.argv[1:5]; L=int(L); g=float(g); im=Image.open(f).convert("RGB"); T=[]
for z in sys.argv[5:]:
    x0,y0,x1,y1=map(float,z.split(",")); c=im.crop((int(x0),int(y0),int(x1),int(y1))); k=L/c.width; c=c.resize((L,int(c.height*k)),Image.LANCZOS); a=np.asarray(c).astype(float)/255; a=np.clip(a,0,1)**(1/g); lo,hi=np.percentile(a,[.5,99.5]); a=np.clip((a-lo)/(hi-lo),0,1); c=Image.fromarray((a*255).astype("uint8")); d=ImageDraw.Draw(c); pas=10**np.floor(np.log10((x1-x0)/4)); pas=pas*(1 if (x1-x0)/pas<14 else 2 if (x1-x0)/pas<28 else 5)
    for v in np.arange(np.ceil(x0/pas)*pas,x1,pas): d.line([((v-x0)*k,0),((v-x0)*k,8)],fill=(255,0,0)); d.text(((v-x0)*k+2,2),"%g"%v,fill=(255,60,60))
    for v in np.arange(np.ceil(y0/pas)*pas,y1,pas): d.line([(0,(v-y0)*k),(8,(v-y0)*k)],fill=(255,0,0)); d.text((2,(v-y0)*k+1),"%g"%v,fill=(255,60,60))
    T.append(c)
H=sum(t.height for t in T); R=Image.new("RGB",(L,H)); y=0
for t in T: R.paste(t,(0,y)); y+=t.height
R.save(o,quality=88); print(im.size,R.size)
