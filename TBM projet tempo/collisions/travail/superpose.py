# superpose.py sortie.png ETAT axe valeur u0 u1 v0 v1 [valeur u0 u1 v0 v1 ...] : coupes de la peau (gris) et des volumes (rouge)
import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/collisions","H:/TBM 980/TBM 960/TBM projet tempo/collisions/outils"]
import numpy as np
from PIL import Image, ImageDraw
import dessin, controle, coupes
def planche(sortie, etat, L, W=760, H=620, mods=None, poses=None):
    (P,N,l),(K,M,lk)=dessin.assemble(mods or controle.MOD(etat), poses or controle.ETATS[etat]); ims=[]
    for axe,v,u0,u1,v0,v1 in L:
        k="xya".index(axe); r=[q for q in range(3) if q!=k]; r=[r[1],r[0]] if axe=="x" else r; r=[0,1] if axe=="a" else [2,1] if axe=="x" else [0,2]
        im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im); e=min((W-40)/(u1-u0),(H-40)/(v1-v0)); f=lambda X:[(20+(p[r[0]]-u0)*e,H-20-(p[r[1]]-v0)*e) for p in X]
        g=10 if u1-u0>60 else 5 if u1-u0>25 else 1
        for q in np.arange(np.ceil(u0/g)*g,u1,g): x=20+(q-u0)*e; d.line([x,20,x,H-20],fill="#eee"); d.text((x-8,H-16),"%g"%q,fill="#888")
        for q in np.arange(np.ceil(v0/g)*g,v1,g): y=H-20-(q-v0)*e; d.line([20,y,W-20,y],fill="#eee"); d.text((0,y-6),"%g"%q,fill="#888")
        for T,c,w in ((P,"#333",1),(K,"#e02020",2)):
            A,B=coupes.coupe(T,k,v)[:2]
            for a,b in zip(A,B):
                if max(a[r[0]],b[r[0]])<u0 or min(a[r[0]],b[r[0]])>u1 or max(a[r[1]],b[r[1]])<v0 or min(a[r[1]],b[r[1]])>v1: continue
                d.line(f([a,b]),fill=c,width=w)
        d.text((24,4),"%s = %g  (%s / %s)"%(axe,v,"xya"[r[0]],"xya"[r[1]]),fill="#000"); ims.append(im)
    n=len(ims); c=2 if n>1 else 1; O=Image.new("RGB",(W*c,H*((n+c-1)//c)),"white")
    for i,im in enumerate(ims): O.paste(im,(W*(i%c),H*(i//c)))
    O.save(sortie)
if __name__=="__main__":
    a=sys.argv; L=[]; i=3
    while i<len(a): L.append((a[i],*map(float,a[i+1:i+6]))); i+=6
    planche(a[1],a[2],L)
