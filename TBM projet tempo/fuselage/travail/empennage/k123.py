# k123.py : dessous de la profondeur redresse, photo au-dessus, rendu au-dessous : k123.py vue,cote,braquage,x0,x1,u0,u1[,g] -> ref/q5.jpg (abscisse x, ordonnee t = a - ligne du tab, avant en haut)
import sys, numpy as np
from k39 import SRC, cam, ech, Image, ImageDraw, VU
from sansblender import E
from cam45 import tourne
def bande2(vue,c,de,x0,x1,u0,u1,s,face=-1):
    n=VU[vue]["photo"]; P,ca=cam(n); I=np.asarray(Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB")).astype(float); k=I.shape[1]/ca["w"]; X=np.linspace(x0,x1,int((x1-x0)*s)); T=np.linspace(u1,u0,int((u1-u0)*s)); z=E.ligne_tab_prof(X); G=[]
    for t in T: a=np.clip(z+t,E.bf_plan(X)+.02,None); G.append(P(tourne(np.stack([c*X,E.y_plan(X,a,face),a],1),de)))
    G=np.array(G); q=VU[vue]; r=Image.open("vues/r_%s.png"%vue).convert("RGB"); B=np.asarray(r).astype(float)
    return ech(I,G[...,0]*k,G[...,1]*k), ech(B,(G[...,0]-q["x0"])*r.size[0]/q["w"],(G[...,1]-q["y0"])*r.size[1]/q["h"])
L=[]
for a in sys.argv[1:]:
    q=a.split(","); x0,x1,u0,u1=map(float,q[3:7]); g=float(q[7]) if len(q)>7 else .7; s=1880/(x1-x0); A=bande2(q[0],int(q[1]),float(q[2]),x0,x1,u0,u1,s)
    for i,p in enumerate(A):
        lo,hi=np.percentile(p,[.5,99.5]); im=Image.fromarray((255*np.clip((p-lo)/(hi-lo),0,1)**(g if i==0 else 1)).astype(np.uint8)); d=ImageDraw.Draw(im)
        for x in range(int(x0),int(x1)+1): d.line([((x-x0)*s,0),((x-x0)*s,5 if x%5 else 12)],fill=(255,0,0)); (x%5==0) and d.text(((x-x0)*s+2,6),str(x),fill=(255,0,0))
        for t in range(int(np.ceil(u0)),int(u1)+1): d.line([(0,(u1-t)*s),(6 if t else 24,(u1-t)*s)],fill=(0,255,0),width=2)
        d.text((40,4),a+(" photo" if i==0 else " rendu"),fill=(0,0,255)); L.append(im)
o=Image.new("RGB",(1880,sum(i.height+4 for i in L))); y=0
for i in L: o.paste(i,(0,y)); y+=i.height+4
o.save("ref/q5.jpg",quality=92); print(o.size)
