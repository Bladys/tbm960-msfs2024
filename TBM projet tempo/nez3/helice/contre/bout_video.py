import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from marq_av import *
from PIL import Image, ImageDraw
print("R_POINTE %.2f"%K.R_POINTE); 
for r in (42,43,43.5,44,44.3,44.6,44.8,44.9,K.R_POINTE): 
    if r<=K.R_POINTE+1e-6: print("R%.2f BA %.2f BF %.2f"%(r,*K.bords(r)))
im=Image.open(W+"cone/c_pale.png").convert("RGB"); k=16; box=(55,108,190,178)
I=im.crop((3*(box[0]-40),3*(box[1]-100),3*(box[2]-40),3*(box[3]-100))).resize(((box[2]-box[0])*k,(box[3]-box[1])*k),3); d=ImageDraw.Draw(I)
def P_(X): x=proj(X,f,rv,t); return [(((a-151.35)/.6-box[0])*k,((b_-56.76)/.6-box[1])*k) for a,b_ in x]
rr=np.r_[np.linspace(40,44,20),np.linspace(44,K.R_POINTE,25)]
for lst,col in (("ba",(255,255,0)),("bf",(255,255,0))):
    X=[]
    for r in rr:
        ex,inn=K.section(r,40); q=ex[0] if lst=="ba" else (ex[-1]+inn[-1])/2; X.append(pts((q[None],np.zeros((0,2))),r,b,Rb,ab)[0])
    d.line(P_(np.array(X)),fill=col,width=2)
ex,inn=K.section(K.R_POINTE,40); d.line(P_(pts((ex,np.zeros((0,2))),K.R_POINTE,b,Rb,ab)),fill=(255,255,0),width=2)
# bandes du modele sur l'extrados
from numpy import interp
def r_st(s): return K.D_STATION+K._K*s
for L_,col in ((K.BANDE_ARGENT,(255,0,0)),(K.BANDE_NOIRE,(255,0,0)),(K.BANDE_BLANCHE,(255,0,0))):
    fr=np.linspace(.09,1,20); X=[]
    for u_ in fr:
        r=r_st(float(interp(u_,[a[1] for a in L_],[a[0] for a in L_]))); ex,inn=K.section(r,80); a=ex[0]; F=(ex[-1]+inn[-1])/2; c=np.hypot(*(F-a)); uu=(F-a)/c; s=(ex-a)@uu; o=np.argsort(s); X.append(pts((np.array([[np.interp(u_*c,s[o],ex[o,0]),np.interp(u_*c,s[o],ex[o,1])]]),np.zeros((0,2))),r,b,Rb,ab)[0])
    d.line(P_(np.array(X)),fill=col,width=2)
I.save("bout_video.png"); print(I.size)
