from PIL import Image, ImageOps, ImageDraw
import numpy as np
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/"
A=Image.open(D+"avions/N883CA_volet_LDG_profil.jpg").convert('RGB')
x0,y0,x1,y1=745,385,885,495; z=12
F=A.crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.LANCZOS)
a=np.asarray(F,float); a=255*np.clip((a-20)/235,0,1)**.55
G=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(G)
cx,cy=756.6,467.9; k=2*.2611
for mm in range(-20,260,20):
    x=(cx+mm*k-x0)*z; d.line([(x,0),(x,12)],fill=(255,0,0),width=2); d.text((x+3,2),str(mm),fill=(255,0,0))
for mm in range(-60,160,20):
    y=(cy-mm*k-y0)*z; d.line([(0,y),(12,y)],fill=(255,0,0),width=2); d.text((14,y-5),str(mm),fill=(255,0,0))
G.save('volets_doc/zoom883.png'); print(G.size)
