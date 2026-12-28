# NOM=x SRC=neuf sur_trace.py : photo F-HAHF + trace | notre prise + le meme trace | notre prise nue
import os, sys; N_=os.environ.get("NOM","h"); sys.argv=["x","aucune"]; src=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0]; src=src.replace('.42+.58*np.clip(n@so,0,1)','.42+'+os.environ.get('SOLEIL','.58')+'*np.clip(n@so,0,1)'); exec(src)
from PIL import ImageOps
w=np.load(D+"calefh_0.npy"); t=np.load("refonte/retours_copie8/prise/trace.npz"); e,x0,y0=t["T"]; Bx=(int(x0),int(y0),int(x0+1171*e),int(y0+1520*e)); E=4.2
F=Image.open("refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg").convert("RGB"); k=F.width/1449; so=eval(os.environ.get("SO","(-.6,.65,-.45)"))
a=rend(rot(w[:3]),w[3:6],w[6],w[7],w[8],Bx,E,so); ph=F.crop(tuple(int(v*k) for v in Bx)).resize(a.size,Image.LANCZOS); ph=ph.point(lambda v:int((v/255)**.6*255))
def trace(im):
    A=np.asarray(im).copy(); H_,W_=A.shape[:2]
    for n,c in (("vert",(120,200,90)),("rouge",(225,70,70))): q=(t[n]*e*E).astype(int); q=q[(q[:,0]<W_)&(q[:,1]<H_)]; A[q[:,1],q[:,0]]=c
    return Image.fromarray(A)
L=[trace(ph),trace(a),a]; R=Image.new("RGB",(sum(i.width+6 for i in L),a.height)); x=0
for i in L: R.paste(i,(x,0)); x+=i.width+6
R.save("refonte/retours_copie8/prise/%s_trace.jpg"%N_,quality=92); print(R.size)
