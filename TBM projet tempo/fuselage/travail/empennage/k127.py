# k127.py : traits du modele (ligne du tab, levre, contour et arete du capot, bouche, vis, guignols) poses sur une photo : k127.py vue,braquage,x0,y0,x1,y1[,cote[,dx,dy]] ... -> ref/q5.jpg
import sys, numpy as np
from k39 import SRC, cam
from sansblender import E
from cam45 import tourne
from PIL import Image, ImageDraw
def loi(k,a): return np.array([float(E._CAR[k](t)) for t in a])
def lignes():
    a=np.linspace(-385.65,-391.13,24); t,b,c,m=(loi(k,a) for k in "TBCD"); inc=np.interp(a,[-391.13,-389.3,-388],[.22,.12,0]); L=[]
    sc=lambda x,a,d:(x,a-.078*np.minimum(a+385.6,0)+.0568*(x-42.32),d)
    for s in (1,-1): L.append(("peau",*sc(42.34+s*t,a,0*a))); L.append(("arete",*sc(42.31+s*b,a+inc*c,c)))
    L.append(("fond",*sc(42.31+0*a,a+inc*m,m)))
    e=np.array([(1.93,0),(1.34,1.56),(-1.34,1.56),(-1.93,0)]); L.append(("bouche",*sc(42.32+e[:,0],-391.13+.22*e[:,1],e[:,1])))
    x=np.linspace(13.6,66,60); L.append(("tab",x,E.ligne_tab_prof(x),0*x)); L.append(("nez",x,E.axe_prof(x)+.0,0*x)); L.append(("bf",x,E.bf_plan(x)+.02,0*x))
    for xb,ab in ((44.37,-389.55),(40.17,-389.55),(42.32,-384.95)): L.append(("vis",*sc(np.array([xb-.2,xb+.2]),np.array([ab,ab]),np.array([.1,.1]))))
    for A,B in ((( 43.3,-390.53,1.12),(43.2,-392.77,.12)),((41.56,-390.62,1.12),(41.5,-392.87,.12))): L.append(("rod",*np.array([A,B]).T))
    return L
COUL=dict(peau=(0,255,0),arete=(255,255,0),fond=(0,255,255),bouche=(255,80,0),tab=(255,0,0),nez=(120,120,255),bf=(255,0,255),vis=(255,255,255),rod=(255,140,200))
if __name__=="__main__":
    O=[]
    for q in sys.argv[1:]:
        q=q.split(","); n=q[0]; de,x0,y0,x1,y1=map(float,q[1:6]); c=int(q[6]) if len(q)>6 else 1; dx,dy=(float(q[7]),float(q[8])) if len(q)>8 else (0,0); P=cam(n)[0]; I=Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB"); W=1400; s=W/(x1-x0); H=int((y1-y0)*s); a=np.asarray(I.transform((W,H),Image.EXTENT,(x0,y0,x1,y1),Image.BICUBIC)).astype(float); lo=np.percentile(a,1); hi=np.percentile(a,99); im=Image.fromarray((255*np.clip((a-lo)/(hi-lo),0,1)**.8).astype(np.uint8)); d=ImageDraw.Draw(im)
        for nom,x,aa,dd in lignes():
            x,aa,dd=np.broadcast_arrays(x,aa,dd); Q=np.stack([c*x,np.array([float(E.y_plan(u,v,-1)) for u,v in zip(x,aa)])-dd,aa],1); u=P(tourne(Q,de))+[dx,dy]; d.line([((p-x0)*s,(r-y0)*s) for p,r in u],fill=COUL[nom],width=2)
        x=np.linspace(8,89,60)
        for f,ex in ((E.levre_bas,0),(E.longeron,0),(lambda x:E.ba_plan(x)-E.corde_boudin(x),0)):
            aa=f(x); Q=np.stack([c*x,E.y_plan(x,aa,-1),aa],1); u=P(Q)+[dx,dy]; d.line([((p-x0)*s,(r-y0)*s) for p,r in u],fill=(0,255,120) if f is not E.longeron else (0,0,0),width=2)
        d.text((60,20),"%s %.1f"%(n,de),fill=(255,0,255)); O.append(im)
    o=Image.new("RGB",(1400,sum(i.height+6 for i in O))); y=0
    for i in O: o.paste(i,(0,y)); y+=i.height+6
    o.save("ref/q5.jpg",quality=92); print(o.size)
