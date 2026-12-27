# redr45.py [d=-6] [t=0] : photo du 960 vu de derriere (guide p. 45) redressee le long des lignes calculees de la derive et de la direction -> ref/t5.jpg ; ecart en px de la photo (.05 in environ)
import sys, numpy as np
sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from cam45 import pr
from PIL import Image, ImageDraw
import mouv_fus_empennage as K, cotes_fuselage as F
O=dict(a.split("=") for a in sys.argv[1:] if "=" in a); D=float(O.get("d",-6)); T=float(O.get("t",0)); v45=np.load("cam45.npy"); I=Image.open("../../recherche/empennage/g960/p45_1.png").convert("RGB"); A=np.asarray(I).astype(float); print(I.size)
M=K.pose({},dict(direction=D,profondeur=0,tab_dir=T,tab_prof=0)); R,Tb=M["QUEUE_DIRECTION"],M["QUEUE_TAB_DIR"]; Y=np.linspace(29.5,75,300)
def lig(x,y,a,m=None):
    x,y,a=np.broadcast_arrays(np.asarray(x,float),y,a); q=np.stack([x,y,a],1); return pr(v45,F.applique(m,q) if m is not None else q)
L={}; b=Y<55.75; y=Y[b]; al=K.ligne_tab_dir(y); ae=K.bf_derive(y)+.01
L["bf tab g"]=lig(K.x_derive(y,ae),y,ae,Tb); L["bf tab d"]=lig(-K.x_derive(y,ae),y,ae,Tb); L["fente tab d"]=lig(-K.x_derive(y,al),y,al,R)
af=K.fente(Y); L["levre d"]=lig(-K.x_derive(Y,af),Y,af)
def silh(sg,m,a0,a1,c):
    S=[]
    for yy in Y:
        a=np.linspace(a0(yy),a1(yy),80); S.append(lig(sg*K.x_derive(np.full(80,yy),a),np.full(80,yy),a,m))
    S=np.array(S); w=np.linspace(S[...,1].min(),S[...,1].max(),400); B=np.full(len(w),-1e9)
    for j in range(S.shape[1]):
        o=np.argsort(S[:,j,1]); u=np.interp(w,S[o,j,1],c*S[o,j,0],left=-1e9,right=-1e9); B=np.maximum(B,u)
    return np.stack([c*B,w],1)[B>-1e8]
L["silh gouv d"]=silh(-1,R,lambda t:float(K.fente(t))-.2,lambda t:float(K.bf_derive(t))+.02,1); L["silh derive d"]=silh(-1,None,lambda t:float(K.ba_derive(t))-.05,lambda t:float(K.fente(t)),1); L["silh derive g"]=silh(1,None,lambda t:float(K.ba_derive(t))-.05,lambda t:float(K.fente(t)),-1)
print({n:(q[0].round(1).tolist(),q[-1].round(1).tolist()) for n,q in L.items()})
V=np.arange(0,125,.25); W=50; s=6; C=[]
from scipy.ndimage import map_coordinates as mc
for n,q in L.items():
    o=np.argsort(q[:,1]); u=np.interp(V,q[o,1],q[o,0],left=np.nan,right=np.nan); g=np.arange(-W/2,W/2,1/s); U=u[:,None]+g[None]; ok=~np.isnan(u); U[~ok]=0; E=np.stack([mc(A[...,c],[np.repeat(V[:,None],len(g),1)-.5,U-.5],order=1,mode="nearest") for c in range(3)],-1); E[~ok]=0; im=Image.fromarray(np.clip(E,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); d.line([(W*s/2,0),(W*s/2,im.height)],fill=(0,255,0))
    for t in range(-25,26,5): d.line([((t+W/2)*s,0),((t+W/2)*s,6 if t%10 else 14)],fill=(255,0,0),width=2)
    for vv in range(0,125,10): d.line([(0,vv*4),(10,vv*4)],fill=(255,0,255),width=2); d.text((12,vv*4-6),str(vv),fill=(255,0,255))
    d.text((60,20),n,fill=(255,0,0)); C.append(im)
o=Image.new("RGB",(sum(c.width+6 for c in C),C[0].height)); x=0
for c in C: o.paste(c,(x,0)); x+=c.width+6
o.save("ref/t5.jpg",quality=92); print(o.size)
