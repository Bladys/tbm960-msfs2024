# k115.py : toute la corde du dessous redressee (abscisse x, ordonnee a compte depuis la levre du modele, avant en haut), photo | rendu ; k115.py vue,x0,x1,cote ...
import sys, numpy as np
from k39 import *
def corde(vue,x0,x1,cote,u0=-20.5,u1=24.5,s=20,g=.6):
    n=VU[vue]["photo"]; P,c=cam(n); I=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); k=I.size[0]/c["w"]; X=np.linspace(x0,x1,int((x1-x0)*s)); T=np.linspace(u0,u1,int((u1-u0)*s)); z=E.levre_bas(X); G=np.array([P(np.stack([cote*X,E.y_plan(X,np.clip(z-t,E.bf_plan(X)+.02,E.ba_plan(X)-.02),-1),z-t],1)) for t in T]); A=np.asarray(I).astype(float); p=ech(A,G[...,0]*k,G[...,1]*k); q=VU[vue]; r=Image.open("vues/r_%s.png"%vue).convert("RGB"); B=np.asarray(r).astype(float); m=ech(B,(G[...,0]-q["x0"])*r.size[0]/q["w"],(G[...,1]-q["y0"])*r.size[1]/q["h"]); return X,T,p,m
if __name__=="__main__":
    L=[]
    for a in sys.argv[1:]:
        v,x0,x1,c=a.split(","); X,T,p,m=corde(v,float(x0),float(x1),int(c)); s=len(T)/(T[-1]-T[0])
        for im,g in ((p,.6),(m,1.)):
            im=Image.fromarray((255*(im/255)**g).clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
            for t in range(int(np.ceil(T[0])),int(T[-1])+1): d.line([(0,(t-T[0])*s),(6 if t%5 else 16,(t-T[0])*s)],fill=(0,255,0),width=2)
            d.text((20,(0-T[0])*s-5),"0",fill=(255,255,0)); d.text((20,4),v+" "+c,fill=(255,255,0)); L.append(im)
    o=Image.new("RGB",(sum(i.width+6 for i in L),max(i.height for i in L))); x=0
    for i in L: o.paste(i,(x,0)); x+=i.width+6
    o.save("ref/q5.jpg",quality=92); print(o.size)
