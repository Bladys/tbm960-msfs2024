# k46.py : ventre arrière redressé (vue de dessous, x vers la gauche, a vers le haut) : photo N2PD de derrière (peau abaissée de d) et rendu ; surface calculée sur une grille lâche puis interpolée
import json,numpy as np,sys
from scipy.interpolate import RectBivariateSpline as Sp
from sansblender import E
from k39 import cam,ech,VU,SRC,Image,ImageDraw
S=E.S; P,c=cam("bl"); D=float(sys.argv[1]) if len(sys.argv)>1 else 1.1; s=70
gx=np.linspace(-6.6,6.6,23); ga=np.linspace(-338.2,-311.8,14); gg=S.ventre(*np.meshgrid(gx,ga)); f=Sp(ga,gx,gg[...,1]); X=np.arange(6.5,-6.5,-1/s); A=np.arange(-312,-338,-1/s); Y=f(A[::-1],X[::-1])[::-1,::-1]; xx,aa=np.meshgrid(X,A)
def redresse(im,d,vue=None,k=1.0):
    G=np.stack([xx,Y-d,aa],-1); p=P(G.reshape(-1,3)).reshape(G.shape[:2]+(2,)); I=np.asarray(im.convert("RGB")).astype(float)
    if vue: q=VU[vue]; u,v=(p[...,0]-q["x0"])*im.size[0]/q["w"],(p[...,1]-q["y0"])*im.size[1]/q["h"]
    else: u,v=p[...,0]*k,p[...,1]*k
    return ech(I,u,v)
ph=Image.open("../../recherche/empennage/photos/"+SRC["bl"]); k=ph.size[0]/c["w"]; a=redresse(ph,D,None,k); b=redresse(Image.open("vues/r_bl_ventre.png"),0,"bl_ventre")
o=Image.new("RGB",(2*len(X)+6,len(A)))
for i,(m,g) in enumerate(((a,.55),(b,.5))):
    im=Image.fromarray((255*(m/255)**g).clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for t in range(-6,7): d.line([((6.5-t)*s,0),((6.5-t)*s,8 if t%2 else 16)],fill=(255,0,0),width=2); d.text(((6.5-t)*s+3,10),str(t),fill=(255,0,0))
    for t in range(-338,-311): d.line([(0,(-312-t)*s),(8 if t%5 else 20,(-312-t)*s)],fill=(0,255,0),width=2); (t%2==0) and d.text((22,(-312-t)*s-6),str(t),fill=(0,255,0))
    o.paste(im,(i*(len(X)+6),0))
o.save("ref/q4.jpg",quality=90); print(o.size)
