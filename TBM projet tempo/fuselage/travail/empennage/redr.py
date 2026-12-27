# redr.py [d=-16.5] [t=-5] : photo N2PD de derriere redressee le long des lignes calculees de la derive et de la direction (levre gauche, fente du tab, bord de fuite gauche et droit, silhouette droite) -> ref/t5.jpg ; ecart en px de la photo
import sys, numpy as np
sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from k39 import cam, ech
from PIL import Image, ImageDraw
import mouv_fus_empennage as K, cotes_fuselage as F
O=dict(a.split("=") for a in sys.argv[1:] if "=" in a); D=float(O.get("d",-16.5)); T=float(O.get("t",-5)); du=float(O.get("du",0)); P,ca=cam("bl"); I=np.asarray(Image.open("../../recherche/empennage/photos/bl7c0508_orig.jpg").convert("RGB")).astype(float); k=I.shape[1]/ca["w"]
M=K.pose({},dict(direction=D,profondeur=0,tab_dir=T,tab_prof=0)); R,Tb=M["QUEUE_DIRECTION"],M["QUEUE_TAB_DIR"]; Y=np.linspace(29.5,101,300)
def proj(q,m=None): q=np.asarray(q,float); return P(F.applique(m,q) if m is not None else q)
def lig(x,y,a,m=None): x,y,a=np.broadcast_arrays(np.asarray(x,float),y,a); return proj(np.stack([x,y,a],1),m)*k
L={}
af=K.fente(Y); L["levre g"]=lig(K.x_derive(Y,af),Y,af)
b=Y<55.75; y=Y[b]; al=K.ligne_tab_dir(y); L["fente tab g"]=lig(K.x_derive(y,al),y,al,R)
ae=K.bf_derive(y)+.01; L["bf tab g"]=lig(K.x_derive(y,ae),y,ae,Tb); L["bf tab d"]=lig(-K.x_derive(y,ae),y,ae,Tb)
yh=Y[~b]; ae=K.bf_derive(yh)+.01; L["bf gouv g"]=lig(K.x_derive(yh,ae),yh,ae,R); L["bf gouv d"]=lig(-K.x_derive(yh,ae),yh,ae,R)
# silhouette droite : maximum de u a v donne sur la face droite de la gouverne
S=[]
for yy in Y:
    a=np.linspace(float(K.fente(yy))+.3,float(K.bf_derive(yy))+.02,80); S.append(lig(-K.x_derive(np.full(80,yy),a),np.full(80,yy),a,R))
S=np.array(S); v=np.linspace(S[...,1].min(),S[...,1].max(),400); best=np.full(len(v),-1e9)
for j in range(S.shape[1]):
    o=np.argsort(S[:,j,1]); u=np.interp(v,S[o,j,1],S[o,j,0],left=-1e9,right=-1e9); best=np.maximum(best,u)
L["silhouette d"]=np.stack([best,v],1)[best>0]
print({n:(q[0].round(0).tolist(),q[-1].round(0).tolist()) for n,q in L.items()})
V=np.arange(60,1540,2.0); W=60; s=5; C=[]
for n,q in L.items():
    o=np.argsort(q[:,1]); u=np.interp(V,q[o,1],q[o,0],left=np.nan,right=np.nan)+du; g=np.arange(-W/2,W/2,1/s); U=u[:,None]+g[None]; ok=~np.isnan(u); U[~ok]=0; E=np.stack([ech(I[...,c],U,np.repeat(V[:,None],len(g),1)) if I.ndim==3 and False else ech(I,U,np.repeat(V[:,None],len(g),1)) for c in (0,)],0)[0]
    E=np.asarray(E); E=E if E.ndim==3 else np.repeat(E[...,None],3,2); E[~ok]=0; im=Image.fromarray(np.clip(E,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); d.line([(W*s/2,0),(W*s/2,im.height)],fill=(0,255,0)); 
    for t in range(-30,31,5): d.line([((t+W/2)*s,0),((t+W/2)*s,6 if t%10 else 14)],fill=(255,0,0),width=2)
    for vv in range(100,1540,100): d.line([(0,(vv-60)/2),(10,(vv-60)/2)],fill=(255,0,255),width=2); d.text((12,(vv-60)/2-6),str(vv),fill=(255,0,255))
    d.text((60,20),n,fill=(255,0,0)); C.append(im)
o=Image.new("RGB",(sum(c.width+6 for c in C),C[0].height)); x=0
for c in C: o.paste(c,(x,0)); x+=c.width+6
o.save("ref/t5.jpg",quality=92); print(o.size)
