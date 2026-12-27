import sys, os
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe","H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/controle"]
from yeux import *; import raster as RR; from PIL import Image
d=os.path.join(A,"projet","model"); s=Scene(modele(REF)+[lod(m,0,d) for m in BORNE+CACHE])
def im(e,l,t=.8,n=700):
    z,i=RR.render(s,e,l,t,n,n); L=np.array([.4,-.6,.5]);L/=np.linalg.norm(L); a=np.full((n,n,3),(120,170,230),np.uint8); k=i>=0; N=s.N[i[k]]; N=N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; g=60+150*np.abs(N@L); m=s.mod[i[k]]; c=np.stack([g,g*np.where(m==0,1,.7),g*np.where(m==0,1,.5)],1); a[k]=c; return a
V=[((-.31,-1.5,-1.4),(0,1,-.4)),((0,-1.6,-3.0),(0,1,0.05)),((-.31,-.63,-1.76),(0,.1,-1)),((-.31,-.57,-3.0),(0,.2,-1))]
Image.fromarray(np.hstack([im(*v) for v in V])).save("dessous.png")
