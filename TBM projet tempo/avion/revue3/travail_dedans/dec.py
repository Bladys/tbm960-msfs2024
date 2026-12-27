# decoupe des vues planes dans un panorama equirectangulaire
import sys, numpy as np, math
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
f, d0, sortie, champ, W, H = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); dirs=[[float(v) for v in s.split(",")] for s in sys.argv[7:]]
X=np.asarray(Image.open(f).convert("RGB")).astype(np.float32); h,w=X.shape[:2]; d0=np.array(d0); up=np.array([0,1.,0]); r0=np.cross(d0,up); r0/=np.linalg.norm(r0); u0=np.cross(r0,d0); L=[]
for d in dirs:
    d=np.array(d); d=d/np.linalg.norm(d); r=np.cross(d,up); r/=np.linalg.norm(r); u=np.cross(r,d); fo=.5*W/math.tan(math.radians(champ)/2); yy,xx=np.mgrid[0:H,0:W]; D=d+((xx+.5-W/2)/fo)[...,None]*r-((yy+.5-H/2)/fo)[...,None]*u; D/=np.linalg.norm(D,axis=2)[...,None]
    lo=np.arctan2(D@r0,D@d0); la=np.arcsin(np.clip(D@u0,-1,1)); x=(lo/(2*math.pi)+.5)*w-.5; y=(.5-la/math.pi)*h-.5; x0=np.floor(x).astype(int); y0=np.clip(np.floor(y).astype(int),0,h-2); a=(x-x0)[...,None]; b=np.clip(y-y0,0,1)[...,None]
    q=(X[y0,x0%w]*(1-a)+X[y0,(x0+1)%w]*a)*(1-b)+(X[y0+1,x0%w]*(1-a)+X[y0+1,(x0+1)%w]*a)*b; L.append(q)
n=len(L); c=2 if n>1 else 1; g=[np.concatenate(L[i:i+c]+[np.zeros_like(L[0])]*(c-len(L[i:i+c])),1) for i in range(0,n,c)]; Image.fromarray(np.clip(np.concatenate(g,0),0,255).astype(np.uint8)).save(sortie,quality=90)
