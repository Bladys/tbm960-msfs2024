# -*- coding: utf-8 -*-
"""coupe du nez au rail interieur : nez commun, nez releve, ame du chariot, galets, rail, vis ; image et jeux"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, numpy as np, math
import cotes_aile as G, pieces_aile_volet as V, mouv_aile_mecavolet as MV, tolerie as T
np.set_printoptions(suppress=True,precision=1,linewidth=200)
SU=V.SU; I=V.T0["I"]; print("bosse max %.1f mm en s %.0f ; hors de la baie %.1f mm en s %.0f"%SU.bosse,"EA EB",V.EA,V.EB)
sv=V.Surface._couvre_chariot; V.Surface._couvre_chariot=lambda self,jeu=5.0:setattr(self,"bosse",(0,0,0,0)); S0=V.Surface(); V.Surface._couvre_chariot=sv
q=SU.ligne(SU.q,I+28); q0=S0.ligne(S0.q,I+28); C=np.array(V.CONTOUR_I); k=int(q[:,0].argmin())
f=q[:k+1]; d=np.where(T.dedans(f,C),-1.,1.)*T.distance(f,C); i=int(d.argmin()); print("jeu mini peau (face) - ame : %.1f mm en s %.0f h %.0f"%(d[i],*f[i])); r=np.hypot(*q.T); m=q[:,0]<100; print("rayon maxi du nez en avant de s=100 : %.1f (levre %.1f)"%(r[m].max(),G.rayon_levre(33.4)*25.4)); print("ecart au nez commun maxi :",np.abs(q-q0).max().round(1))
for t in (16,34,44,52,60,68,76,90,120,200,300,400): a,b=SU.ligne(SU.q,I+t),S0.ligne(S0.q,I+t); print("t",t,"releve %.1f"%np.linalg.norm(a-b,axis=1).max(),end=" ; ")
print()
from geo import Piece
import bpy
W,H,k_=1500,900,5.0; ox,oy=-170,490
img=np.ones((H,W,3))*1.0
def pix(P): P=np.asarray(P); return np.stack([(P[:,0]-ox)*k_,(oy-P[:,1])*k_],1)
def tr(P,col,ferme=False,e=1):
    P=pix(P); P=np.concatenate([P,P[:1]]) if ferme else P
    for a,b in zip(P[:-1],P[1:]):
        n=int(np.abs(b-a).max())+2; z=(a+(b-a)*np.linspace(0,1,n)[:,None]).round().astype(int)
        for dx in range(e):
            for dy in range(e): u=z+(dx,dy); ok=(u[:,0]>=0)&(u[:,0]<W)&(u[:,1]>=0)&(u[:,1]<H); img[u[ok,1],u[ok,0]]=col
th=np.linspace(0,2*math.pi,60)
tr(q0,(1,.5,.5)); tr(q,(.8,0,0),e=2); tr(q-V.EP*V.Surface._n2(q),(.9,.6,.6)); tr(C,(0,0,.8),True,2)
for s,h in MV.GAL["I"]: tr(np.stack([s+21*np.cos(th),h+21*np.sin(th)],1),(0,.5,0))
an=np.radians(np.linspace(-20,20,60)); tr(np.stack([471*np.sin(an),471*np.cos(an)],1),(.5,.5,.5)); tr(np.stack([476.8*np.sin(an),476.8*np.cos(an)],1),(0,0,0))
p,e=G.RAIL_I.sht(G.pivot(G.RAIL_I))[:2],MV.ECR["I"][:2]; u=(e-p)/np.linalg.norm(e-p); n=np.array([-u[1],u[0]])
for z in (-10.3,10.3): tr(np.array([p+z*n,e+z*n]),(.6,.4,0))
tr(np.array([[-130,V.H_RETOUR],[-100,V.H_RETOUR]]),(1,0,1))
out=bpy.data.images.new("c",W,H); a=np.ones((H,W,4)); a[:,:,:3]=img[::-1]; out.pixels.foreach_set(a.ravel().astype(np.float32)); out.filepath_raw=V.__file__.replace("aile\\pieces_aile_volet.py","").replace("aile/pieces_aile_volet.py","")+"travail/aile/volet/vues/coupe_i.png"; out.file_format="PNG"; out.save(); print(out.filepath_raw)
