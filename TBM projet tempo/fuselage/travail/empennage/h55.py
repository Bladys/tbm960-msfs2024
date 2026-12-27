# h55.py : levre basse du plan fixe, relevee sur trois photos, puis triangulee (y, a) pour chaque x
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from h44 import cam
from sansblender import E
Image.MAX_IMAGE_PIXELS=None
SRC={"bl":"../../recherche/empennage/photos/bl7c0508_orig.jpg","p2":"../../recherche/empennage/photos/n2pd_4210_3840.jpg","ri":"../../recherche/empennage/photos/riat19_orig.jpg"}
IMG={k:np.asarray(Image.open(v).convert("L")).astype(float) for k,v in SRC.items()}
C={k:cam(k) for k in SRC}
def P(x,a,dy=0,s=1): x=np.asarray(x,float); return np.stack([s*x,E.y_plan(x,a,-1)+dy,np.broadcast_to(np.asarray(a,float),x.shape)],-1)
def profil(k,x,s,d0,d1,n=121,larg=.8,m=9):
    """luminance le long de a (levre_bas + d), moyennee sur +-larg en x"""
    d=np.linspace(d0,d1,n); T=[]
    for xx in x+np.linspace(-larg,larg,m): uv=C[k](P(np.full(n,xx),E.levre_bas(xx)+d,0,s)); T.append(map_coordinates(IMG[k],[uv[:,1],uv[:,0]],order=1))
    return d,np.median(T,0)
if __name__=="__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f,A=plt.subplots(3,2,figsize=(18,16)); X=(8,16,24,32,40,50,56,64,72,80,86)
    for i,(k,s) in enumerate((("p2",1),("bl",1),("bl",-1),("ri",1),("ri",-1))):
        ax=A.flat[i]
        for j,x in enumerate(X): d,v=profil(k,x,s,-2,5); ax.plot(d,v-j*18,label="x %d"%x); ax.text(-2,(v-j*18)[0],str(x))
        ax.set_title("%s %+d"%(k,s)); ax.grid(True); ax.set_xticks(np.arange(-2,5.1,.5))
    plt.tight_layout(); plt.savefig("ref/r10.png",dpi=70)
