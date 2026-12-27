import exporte, noyau, numpy as np, sys
from noyau import unit
from PIL import Image, ImageDraw
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exporte.tout()
D=lambda no,il,s=0: [n for n in noyau.NAPPES if n.noeud==no and n.ile==il][s]
VUES=[("vitre_d",[("COQ_PAROI_D","vitre_d"),("COQ_PLAFOND","pb_M")],[.2,.5,.8]),("porte",[("POR_013","vp"),("COQ_PAROI_G","entourage_porte"),("POR_013","chant_clair")],[.2,.55,.85]),("pb",[("COQ_PLAFOND","pb_M")],[2.3,3.4,1.5])]
im=Image.new("RGB",(1500,1500),"white"); dr=ImageDraw.Draw(im)
def trace(N,u,o,ex,ey,x0,y0,k,coul):
    v=np.linspace(N.V[0],N.V[-1],400); X=N.f(np.array([u,u+1e-6]),v)[0]; P=N.f(np.array([u,u+1e-6]),N.V)[0]; f=lambda A:[(x0+((p-o)@ex)*k,y0-((p-o)@ey)*k) for p in A]; dr.line(f(X),fill=coul,width=2); [dr.ellipse((a-3,b-3,a+3,b+3),outline="black") for a,b in f(P)]; dr.line(f(P),fill=(180,180,180))
for r,(nom,L,us) in enumerate(VUES):
    for c,u in enumerate(us):
        N0=D(*L[0]); B=N0.f(np.array([u-.01,u,u+.01]),N0.V); t=unit(B[2,0]-B[0,0]); o=B[1].mean(0); ex=unit(np.cross(t,[0,1.,0])) ; ey=np.cross(ex,t); x0,y0=250+500*c,250+500*r; k=50 if nom!="pb" else 40; dr.text((500*c+6,500*r+4),"%s u=%.2f"%(nom,u),fill="black")
        for q,(no,il) in enumerate(L):
            N=D(no,il); uu=np.linspace(N.U[0],N.U[-1],3000); vm=np.array([N.V[0],N.V[-1]]); E=N.f(uu,vm); i=np.abs((E[:,1 if q==0 else 0]-o)@t) + (np.linalg.norm(E.mean(1)-o,axis=1)>12)*100; i=int(i.argmin()) if q else int(np.abs(uu-u).argmin()); trace(N,uu[i],o,ex,ey,x0,y0,k,[(200,30,30),(30,60,200),(20,150,60)][q])
im.save("images/coupes2.png")
