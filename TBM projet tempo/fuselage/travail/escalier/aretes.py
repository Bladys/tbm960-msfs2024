# aretes vives du modele ferme projetees sur une image quelconque : dessine(image, q, sortie, zone, ech)
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, coupe
from PIL import Image, ImageDraw
from rangee3 import Rm, proj
def aretes(noms,f="tout.npz",ang=30,sauf=()):
    O=[]
    for n,g,m,v,t in coupe.charge(f):
        if not any(n.startswith(q) for q in noms) or any(n.startswith(q) for q in sauf): continue
        v=np.asarray(v); t=np.asarray(t); k=np.round(v,4); u,i=np.unique(k,axis=0,return_inverse=True); i=i.ravel(); T=i[t]; N=np.cross(u[T[:,1]]-u[T[:,0]],u[T[:,2]]-u[T[:,0]]); l=np.linalg.norm(N,axis=1); ok=l>1e-9; T,N=T[ok],N[ok]/l[ok,None]; D={}
        for q,(a,b,c) in enumerate(T):
            for x,y in ((a,b),(b,c),(c,a)): D.setdefault((min(x,y),max(x,y)),[]).append(q)
        E=[e for e,w in D.items() if len(w)!=2 or N[w[0]]@N[w[1]]<np.cos(np.radians(ang))]
        if E: O.append((n,u[np.array(E)]))
    return O
COL={"ESC_CONTRE":"cyan","ESC_LIMON":"yellow","ESC_MARCHE_BAS":"lime","ESC_MARCHE_MI":"orange","ESC_PAL":"magenta","ESC_GALET":"red","RAMPE":"red","ESC_BARRES":"white"}
def dessine(im,q,sortie,zone,ech,O):
    c=im.crop(zone).resize((int((zone[2]-zone[0])*ech),int((zone[3]-zone[1])*ech)),Image.LANCZOS); d=ImageDraw.Draw(c); R=Rm(q[3:6])
    for n,E in O:
        z=(E.reshape(-1,3)-q[:3])@R[2]; P=((proj(q,E.reshape(-1,3))-np.array(zone[:2]))*ech).reshape(-1,2,2); z=z.reshape(-1,2).min(1); col=next((c_ for k,c_ in COL.items() if n.startswith(k)),"white")
        for p,w in zip(P,z):
            if w>1: d.line([tuple(p[0]),tuple(p[1])],fill=col)
    c.save(sortie); print(sortie,c.size)
