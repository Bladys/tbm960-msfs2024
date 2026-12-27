import re,subprocess,sys,json
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
RAY,TH1,NOEUDS=3.0,183.0,[90,91,92,92.6,93.2,93.8,94.4,95,95.6,96.2,96.8,97.4,98,98.7,99.4,100.2]
q8,w8,_=au([88.0]); A=(q8+.34*w8)[0]; dA=np.array([math.cos(127*RAD),math.sin(127*RAD)]); B=np.array([7.0,-115.74]); d1=np.array([math.cos(TH1*RAD),math.sin(TH1*RAD)])
l,m=np.linalg.solve(np.c_[dA,d1],B-A); I=A+l*dA; f=(TH1-127)*RAD
# rotation a courbure en cloche (vitesse nulle aux deux bouts)
t=np.linspace(0,1,400); th=127*RAD+f*(t-np.sin(2*np.pi*t)/(2*np.pi)); p=np.cumsum(np.c_[np.cos(th),np.sin(th)],0)/400; Lg=RAY*f*1.35; p*=Lg; a,b=np.linalg.solve(np.c_[dA,d1],p[-1]); S0=I-a*dA; print("coin %s, virage de %s a %s"%(I.round(2),S0.round(2),(S0+p[-1]).round(2)))
Q=np.r_[[A-3*dA],S0+p,[B+6*d1]]
def vise(s):
    q,w,_=au([s]); x=(Q-q[0])@w[0]; t=(Q-q[0])@np.array([-w[0][1],w[0][0]]); j=np.nonzero(np.diff(np.sign(t))!=0)[0]; e=[x[k]-t[k]*(x[k+1]-x[k])/(t[k+1]-t[k]) for k in j if abs(x[k])<3]; return e[0]
def mesure(s):
    q,w,_=au([s]); e=np.arange(-2.2,1.0,.01); d=np.arange(-3.7,-1.6,.05); E,D=np.meshgrid(e,d,indexing="ij"); g=f_haut(K.point(np.repeat(q,E.size,0)+E.ravel()[:,None]*w[0],D.ravel()),1).reshape(E.shape); k=np.nonzero((g<0).any(1))[0].max(); h=g[k].min(); return e[k]
V=np.array([vise(s) for s in NOEUDS]); M_=np.array([mesure(s) for s in NOEUDS]); fa=lisse_(np.array(NOEUDS,float),91.5,94.5)*1.0; V=np.where(np.array(NOEUDS)>94,np.interp(NOEUDS,[94.4,95,95.6,96.2,96.8,97.4,98,98.7,99.4,100.2],[.20,-.09,-.59,-.955,-1.175,-1.255,-1.325,-1.424,-1.408,-1.384]),V); cible=V-.10*(1-fa)          # le volume finit .10 en dedans de la baguette, qui s'efface de 90 a 94,5
r=REL(K.point(au(NOEUDS)[0]+.25*au(NOEUDS)[1],-2.8)); 
le=pch(np.array(NOEUDS,float),[(a_,b_) for a_,b_,_ in P.LEVRE_H])
for z in zip(NOEUDS,V,cible,M_,le,r[17]): print("s %.1f vise %+.3f cible volume %+.3f mesure %+.3f le %+.3f tl %.2f"%z)
if len(sys.argv)>1:
    n=le+np.clip((cible-M_)/np.maximum(1-r[17],.25),-.8,.8); n=np.where(np.array(NOEUDS)>97.9,-1.35,np.maximum(n,-1.35)); prof=pch(np.array(NOEUDS,float),[(89.8,3.03),(91,2.96),(92,2.80),(93,2.58),(94,2.42),(95,2.44),(96,2.60),(97,2.80),(98,3.0),(100.2,3.3)]); s=open("prepare.py",encoding="utf8").read(); i=s.index("LEVRE_H = ["); j=s.index("]",i); L=[x for x in eval(s[i+10:j+1]) if x[0]<89.9]+[(float(a_),round(float(b_),3),round(float(c_),2)) for a_,b_,c_ in zip(NOEUDS,n,prof)]; s=s[:i]+"LEVRE_H = "+repr(L)+s[j+1:]; open("prepare.py","w",encoding="utf8").write(s); print("ecrit")
