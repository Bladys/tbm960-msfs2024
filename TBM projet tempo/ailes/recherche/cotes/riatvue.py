import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from riat import *
from PIL import ImageDraw
im=Image.open(E+'photos/riat19_orig.jpg').convert('RGB'); x0,y0,x1,y1=1750,1350,3800,3700; s=.9
c=im.crop((x0,y0,x1,y1)); c=Image.fromarray((np.clip(np.asarray(c,float)/255,0,1)**.7*255).astype('uint8')).resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS); d=ImageDraw.Draw(c)
for k,(n,sg,P) in L.items():
    for u,v in P: X,Y=(u-x0+.5)*s,(v-y0+.5)*s; d.ellipse([X-2,Y-2,X+2,Y+2],outline=(255,0,0) if n=='LE' else (255,255,0))
c.save(OUT+'v_riat_bords.jpg',quality=90); print(c.size)
