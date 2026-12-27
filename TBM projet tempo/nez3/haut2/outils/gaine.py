# contour de la grosse gaine rouge projete sur z1ljcq (TBM 900, deux calages) et sur 28kemb (TBM 960)
from v28 import *
import math
from PIL import Image, ImageDraw
S0="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
def axe(s,g):
    X,A,R,C0,RC,ANG,B=g; L=RC*math.radians(ANG); f=math.radians(ANG)*min(max(s/L,0),1); c=np.array([X,C0-RC*math.sin(f),A-RC*(1-math.cos(f))]); t=np.array([0,-math.cos(f),-math.sin(f)]); return c+t*(s if s<0 else max(s-L,0)),t
def anneau(s,g,n=60):
    c,t=axe(s,g); u=np.array([1.,0,0]); v=np.cross(t,u); R=g[2]; return [c+R*(math.cos(a)*u+math.sin(a)*v) for a in np.linspace(0,2*math.pi,n)]
G0=(4.42,-72.40,2.40,-13.00,2.60,80.0,.20); L=lambda g: g[4]*math.radians(g[5])+g[6]
if __name__=="__main__":
    import sys
    g=G0 if len(sys.argv)<2 else tuple(float(x) for x in sys.argv[1].split(","))
    pj28,C,c=vue("28kembv")
    for n in ("j7","j9","z1p"):
        P=np.array([CAMS[n][0](p)[0] for p in anneau(L(g),g)]); print(n,"bouche x %d-%d y %d-%d centre (%d,%d)"%(P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),P[:,0].mean(),P[:,1].mean()))
    for s in (0,1.2,2.4,L(g)):
        P=np.array([pj28(p)[0] for p in anneau(s,g)]); print("28kemb s %.1f"%s,"x %d-%d y %d-%d"%(P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max()))
    im=Image.open(S0+"train/photos/z1ljcq.jpg").convert("RGB"); z=im.crop((330,120,680,340)).resize((1400,880),Image.LANCZOS); d=ImageDraw.Draw(z)
    for n,col in (("j7",(0,255,255)),("j9",(255,255,0))):
        for s in (0,1.2,2.4,L(g)): d.line([tuple((CAMS[n][0](p)[0]-(330,120))*4) for p in anneau(s,g)],fill=col,width=2 if s<L(g) else 4)
    z.save(S0+"nez3/haut2/img/gaine_z1.png")
