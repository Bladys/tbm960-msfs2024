# pose la vraie piece (rail externe, 0.39 mm/px) sur la photo N883CA (261 px/m, agrandie 14x) ; hypotheses sur la position du centre C par rapport au coin bas de la coupe
from PIL import Image, ImageOps, ImageDraw
import numpy as np, sys
from scipy.ndimage import map_coordinates
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/"
A=Image.open(D+"avions/N883CA_volet_LDG_profil.jpg").convert('RGB')
R=Image.open(D+"bas_N101NX/rail_externe_RH_T700A5755054001_2150904.jpg").convert('RGB')
x0,y0,x1,y1=700,300,1010,580; z=6
F=np.asarray(A.crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.BICUBIC),float); F=255*(F/255)**.6
r=np.asarray(R,float); 
# coin bas arriere du carenage fixe dans la photo 2x : (756.6,467.9)
cx,cy=756.6,467.9; k=2*.2611  # px(2x) par mm
def pose(dx,dy,rot,mm=.39,out=None,alpha=.5):
    """dx : C a dx mm en arriere du coin ; dy : C a dy mm sous le coin ; rot : degres horaires"""
    H,W=F.shape[:2]; Y,X=np.mgrid[0:H,0:W]; u=(X+.5)/z+x0; v=(Y+.5)/z+y0
    a=(u-cx)/k-dx; b=(v-cy)/k-dy           # mm, relatifs a C (x arriere, y bas)
    t=np.radians(rot); a2=(a*np.cos(t)+b*np.sin(t))/mm+752.1; b2=(-a*np.sin(t)+b*np.cos(t))/mm+1078.5
    S=np.stack([map_coordinates(r[...,i],[b2,a2],order=1,cval=0) for i in range(3)],-1)
    # masque : la piece est claire (creme) ou rebord sombre ; on garde les pixels clairs
    m=(S.mean(-1)>120)&(a2>0)&(a2<1279)&(b2>240)&(b2<630)
    o=F.copy(); o[m]=o[m]*(1-alpha)+np.array([255,60,0])*alpha
    return o
P=[(1,171,0),(35,164,1),(35,164,0),(1,171,9)]
ims=[Image.fromarray(F.clip(0,255).astype(np.uint8))]+[Image.fromarray(pose(*p).clip(0,255).astype(np.uint8)) for p in P]
w,h=ims[0].size; o=Image.new('RGB',(w*2+10,h*2+10))
for i,(im,t) in enumerate(zip([ims[0],ims[1],ims[2],ims[4]],['photo','C=coupe+1','C=coupe+35 rot1','C=coupe+1 rot9'])):
    ImageDraw.Draw(im).text((10,10),t,fill=(255,0,255)); o.paste(im,((i%2)*(w+10),(i//2)*(h+10)))
o.resize((o.width//2,o.height//2),Image.LANCZOS).save('volets_doc/superpose.png'); print(o.size)
