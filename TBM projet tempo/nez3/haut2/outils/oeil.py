# grandeur et place de l'oeil arriere du verin sur z1ljcq : cercle de rayon r dans le plan x = cte
from v28 import *
import math
from PIL import Image, ImageDraw
def cercle(x,y,a,r,n=80): return [np.array([x,y+r*math.cos(t),a+r*math.sin(t)]) for t in np.linspace(0,2*math.pi,n)]
for x in (-4.3,-3.7,-3.06):
    for r in (1.0,1.25,1.54):
        L=[]
        for n in ("j7","j9"):
            P=CAMS[n][0](cercle(x,-16.3,-77.8,r)); L.append((P[:,0].max()-P[:,0].min(),P[:,1].max()-P[:,1].min()))
        print("x",x,"r",r,"boite px",np.round(np.mean(L,0),0))
for x in (-4.3,-4.0,-3.7,-3.4,-3.06,-2.9): print("visee (684,142) au plan x",x,np.round(np.mean([auplan(n,684,142,0,x) for n in ("j7","j9")],0),2))
im=Image.open(W+"/train/photos/z1ljcq.jpg").convert("RGB"); z=lum(im.crop((600,60,760,220)),2.2,.5).resize((1120,1120),Image.LANCZOS); w=z.copy(); d=ImageDraw.Draw(w)
for n,col in (("j7",(0,255,255)),("j9",(255,255,0))):
    for x,r in ((-3.06,1.54),(-4.3,1.54),(-3.06,.72)): d.line([tuple((q-(600,60))*7) for q in CAMS[n][0](cercle(x,-16.3,-77.8,r))],fill=col,width=2)
o=Image.new("RGB",(2250,1120),"white"); o.paste(z,(0,0)); o.paste(w,(1130,0)); o.save(W+"/nez3/haut2/img/oeil_z1.png")
