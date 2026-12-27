# distance entre l'axe de la bielle de porte droite et l'axe du verin selon la sortie, pour plusieurs valeurs de K (modifie en memoire seulement)
import sys, types, re, math, numpy as np
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); SRC=open(W+"/train/src/cotes_train.py",encoding="utf-8").read()
def charge(u=2.0,v=1.8,x=-1.55):
    s=SRC.replace("-1: dict(u=2.0, v=1.8)}","-1: dict(u=%r, v=%r)}"%(u,v)).replace("-1: -1.55}","-1: %r}"%x); m=types.ModuleType("k"); m.__file__=W+"/train/src/cotes_train.py"; exec(compile(s,"k","exec"),m.__dict__); return m
def seg(p,q,a,b,n=121):
    t=np.linspace(0,1,n)[:,None]; P=p+t*(q-p); d=b-a; k=np.clip((P-a)@d/(d@d),0,1); D=np.linalg.norm(P-(a+k[:,None]*d),axis=1); i=D.argmin(); return D[i],P[i]
S=np.r_[np.linspace(0,.05,11),np.linspace(.06,1,40)]
def essai(**k):
    m=charge(**k); best=(9,0,0); A0=m._pt(m.m_porte(-1,m.ouverture(-1)),m.accroche(-1)); P0=m._bout(-1,0)
    for s in S:
        M=m.etat(float(s),None if s<1 else 0.); B=M["BIELLE_PORTE_D"]; V=M["VERIN_CORPS"]; T=M["VERIN_TIGE"]; f=lambda M_,p: (M_@np.r_[np.asarray(p,float),1])[:3]
        d,p=seg(f(B,P0),f(B,A0),np.array(m.VERIN_AR),f(T,m.AXE_VERIN)); best=min(best,(d,s,tuple(np.round(p,1))))
    return best,m
b,m=essai(); print("actuel : distance mini des axes %.2f a la sortie %.3f en %s ; course %.1f/%.1f, L bielle %.2f"%(b[0],b[1],b[2],m.COURSE[-1],m.COURSE[1],m.L_BIELLE[-1]))
for x in (-1.55,-1.4,-1.25,-1.1,-.95,-.8):
    print("x levier %.2f :"%x,"  ".join("u %.1f %.2f(s%.2f)"%(u,*essai(u=u,x=x)[0][:2]) for u in (2.0,2.5,3.0,3.5)))
for v in (1.0,1.4,1.8,2.2): print("v %.1f :"%v,"  ".join("u %.1f %.2f(s%.2f)"%(u,*essai(u=u,v=v)[0][:2]) for u in (2.0,2.5,3.0,3.5)))
