# $PY plan.py x1,x2,.. [extra.pkl] : coupes en travers du montant ; t depuis le bord de glace (+ montant, - vitre) ; z sous S (mm)
import sys,pickle,colorsys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K, pieces6_porte as M
from PIL import Image, ImageDraw, ImageFont
O_=pickle.load(open(T+"refonte/porte6/src/travail_prise/objets.pkl","rb")); c0=K.C("vitre_porte"); xs=[float(a) for a in sys.argv[1].split(",")]; extra=pickle.load(open(sys.argv[2],"rb")) if len(sys.argv)>2 else {}
E=6; X0,X1,Z0,Z1=-45,90,-14,76; w,h_=(X1-X0)*E,(Z1-Z0)*E; im=Image.new("RGB",(w*len(xs),h_+10),"white"); d=ImageDraw.Draw(im); f=ImageFont.truetype("arial.ttf",13)
for ix,x in enumerate(xs):
    q=c0.a([x]); P=K.point(q)[0]; N=K.normale(q)[0]; n=c0.normale([x]); W0=K._unit(K._ev(K._CS,q,1,0)*n[:,:1]+K._ev(K._CS,q,0,1)*n[:,1:])[0]; L=np.cross(W0,N); W=np.cross(N,L); W*=np.sign(W@W0)
    v=K.verre("vitre_porte"); vq,_=v.proche(q); tg=float((K.exterieur(v.a(vq),12)[0]-P)@W*25.4); p=lambda t,z:(ix*w+(t-X0)*E,(z-Z0)*E)
    for g in range(-40,90,10): d.line([p(g,Z0),p(g,Z1)],fill=(225,225,225) if g else (150,150,150)); d.text(p(g,Z0),str(g),fill="gray",font=f)
    for g in range(-10,76,10): d.line([p(X0,g),p(X1,g)],fill=(225,225,225)); d.text(p(X0,g),str(g),fill="gray",font=f)
    leg=[]
    def coupe(nom,h,t,ep=1,col=None):
        s=((h-P)@L)[t]; g=(s.min(1)<0)&(s.max(1)>=0); S=[]
        for a,b in zip(t[g],s[g]):
            e=[h[a[i]]*(1-b[i]/(b[i]-b[(i+1)%3]))+h[a[(i+1)%3]]*(b[i]/(b[i]-b[(i+1)%3])) for i in range(3) if (b[i]<0)!=(b[(i+1)%3]<0)]
            if len(e)==2: e=np.array(e)-P; z=np.c_[(e@W)*25.4-tg,-(e@N)*25.4]; S.append(z) if abs(z).max()<130 else None
        S=[z for z in S if (z[:,0]>X0).any() and (z[:,0]<X1).any() and (z[:,1]<Z1).any()]
        if not S: return
        c=col or tuple(int(255*u) for u in colorsys.hsv_to_rgb(len(leg)*.381%1,1,.75)); leg.append((nom,c))
        for z in S: d.line([p(*z[0]),p(*z[1])],fill=c,width=ep)
    for nom,(h,t,m) in O_.items():
        if not(extra and nom.endswith("PP_GARNITURE_HAUT")): coupe(nom.split("/")[1],h,t,2)
    for nom,(h,t) in extra.items(): coupe(nom,h,t,3,(0,0,0))
    qq=v.a(vq)+v.normale(vq)*np.linspace(-100,60,80)[:,None]/25.4
    for dd in (0,1.2,9.2): Y=K.exterieur(qq,dd)-P; d.line([p(a,b) for a,b in zip((Y@W)*25.4-tg,-(Y@N)*25.4)],fill="blue")
    for i,(nom,c) in enumerate(leg): d.text(p(48,-12+i*2.6),nom,fill=c,font=f)
    d.text(p(-44,72),"x %.0f"%x,fill="black",font=f)
im.save(T+"refonte/porte6/src/travail_prise/coupes.png"); print(im.size)
