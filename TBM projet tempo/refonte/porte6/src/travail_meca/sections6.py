"""$PY sections6.py <sortie.jpg> l1,l2,... [echelle] : coupes en travers du jeu de porte (t a droite = dehors du contour, h vers le bas = sous S) ; relancer scene6.py (bl) avant"""
import sys,numpy as np; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import peau as K
from PIL import Image,ImageDraw; A_=sys.argv[1:]; Z=np.load("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_meca/scene6.npz"); P,M=Z["P"],Z["M"]
c=K.C("porte_pilote"); LL=[float(v) for v in A_[1].split(",")]; W,H=640,640; ech=float(A_[2]) if len(A_)>2 else 8.; im=Image.new("RGB",(W*min(3,len(LL)),H*((len(LL)+2)//3)),"white"); d=ImageDraw.Draw(im)
g=Z["n"].astype(object); cols={}; pal=[(200,0,0),(0,90,200),(0,140,0),(200,120,0),(150,0,180),(0,150,160),(90,90,90),(120,70,20),(255,0,160),(0,0,0)]
for k,l in enumerate(LL):
    o=K.point(c.a(l))[0]; N=K.normale(c.a(l))[0]; X=K.point(c.a(l)+c.normale(l)*.05)[0]-o; X=X-(X@N)*N; X/=np.linalg.norm(X); Y=np.cross(N,X); s=(P-o)@Y; e=np.flatnonzero((s.min(1)<0)&(s.max(1)>0)); x0,y0=W*(k%3),H*(k//3)
    d.text((x0+5,y0+5),"l %g"%l,fill=0)
    for i in e:
        q=[]
        for a,b in ((0,1),(1,2),(2,0)):
            if s[i,a]*s[i,b]<0: f=s[i,a]/(s[i,a]-s[i,b]); p=P[i,a]+(P[i,b]-P[i,a])*f-o; q.append((p@X*25.4,-p@N*25.4))
        if len(q)<2 or max(abs(v[0]) for v in q)>160: continue
        n=g[M[i]]; cl=cols.setdefault(n,pal[len(cols)%10]); f=lambda v:(min(max(x0+W/2+v[0]*ech,x0),x0+W-1),min(max(y0+40+v[1]*ech,y0),y0+H-1)); 
        if any(abs(v[0])>W/2/ech or not -5<v[1]<(H-40)/ech for v in q): continue
        d.line([f(q[0]),f(q[1])],fill=cl,width=2)
    d.line([x0+W/2-2*ech,y0+34,x0+W/2+2*ech,y0+34],fill=0,width=3); d.rectangle([x0,y0,x0+W-1,y0+H-1],outline=0)
for i,(n,cl) in enumerate(cols.items()): d.text((8,24+11*i),n,fill=cl)
im.save(A_[0],quality=88)
