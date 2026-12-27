from mes import *
from scipy.optimize import least_squares
from m_nez4 import DAT, Rv, dligne, uf
import json
V="3l95vt"; R0,t0,f0,c0,o0,w0=cam(V)
def pjc(P,x):
    R=Rv(np.radians(x[:3]))@R0; t=t0+x[3:6]; f=f0*(1+x[6]); X=np.asarray(P,float).reshape(-1,3)@R.T+t; q=c0+f*X[:,:2]/X[:,2:]; return (q-o0)/w0*1172
pt3=lambda c,u,v,b,deg: ouvre(c,u,v,-45.05-b,deg)
def ligne(c,fu,v,bs,pts,x,deg):
    Q=pjc(np.array([pt3(c,fu(b),v,b,deg) for b in bs]),x); r=[]
    for p in np.array(pts,float):
        d=[]
        for q0,q1 in zip(Q[:-1],Q[1:]):
            e=q1-q0; t=np.clip((p-q0)@e/(e@e),0,1); w=p-q0-t*e; d.append((np.linalg.norm(w),np.sign(e[0]*(p-q0)[1]-e[1]*(p-q0)[0])))
        m=min(d); r.append(m[0]*m[1])
    return np.array(r)
BS=np.linspace(0,42,15); H={1:.58,-1:.72}
def res(x,detail=False,reg=1.0):
    g={}
    for c in (1,-1):
        d=DAT[c]; M=d["M"]; deg=x[7] if c>0 else x[8]; pj=lambda u,v,b: pjc(pt3(c,u,v,b,deg),x)[0]
        g["pin%d"%c]=pj(0,0,.05)-np.array(M["pin"]); g["noir%d"%c]=np.array([dligne(p,pj(1.2,0,0),pj(5.9,0,0)) for p in M["noir_ext"]])
        g["coin%d"%c]=pj(uf(.1)-.05,0,.1)-np.array(M["coin"]); g["arete%d"%c]=ligne(c,uf,0.,BS,d["ar"],x,deg)
    g["reg"]=reg*np.r_[x[:3]/1.0,x[3:6]/1.0,x[6]/.03]
    return g if detail else np.concatenate(list(g.values()))
if __name__=="__main__":
    from scipy.optimize import brentq
    s=least_squares(res,[.1,.1,.1,0,0,0,0,87,77.5],diff_step=1e-4,loss="soft_l1"); x=s.x
    print("camera rot",np.round(x[:3],2),"trans",np.round(x[3:6],2),"focale %+.3f"%x[6],"portes %.1f %.1f"%(x[7],x[8]))
    for k,v in res(x,True).items(): print("   %-8s"%k,np.round(v,1))
    json.dump(x.tolist(),open(W+"travail/trappes/cam3l.json","w"))
    for c in (1,-1):
        deg=x[7] if c>0 else x[8]
        for nom,pts,hs in (("crete",DAT[c]["cr"],(.40,.58,.72) if c>0 else (.64,.72,.80)),("pied",DAT[c]["pi"],(.14,))):
            for h in hs:
                out=[]
                for p in pts:
                    g=lambda e: ligne(c,lambda b:uf(b)-e,h,np.linspace(0,42,30),[p],x,deg)[0]
                    es=np.linspace(-.5,4,46); G_=np.array([g(e) for e in es]); k=np.where(np.sign(G_[:-1])*np.sign(G_[1:])<0)[0]
                    if len(k):
                        e=brentq(g,es[k[0]],es[k[0]+1]); Q=pjc(np.array([pt3(c,uf(b)-e,h,b,deg) for b in np.linspace(0,42,85)]),x); b=np.linspace(0,42,85)[np.argmin(np.linalg.norm(Q-np.array(p),axis=1))]; out.append("%.2f@%.0f"%(e,b))
                    else: out.append("-")
                print("  porte",c,nom,"h %.2f :"%h," ".join(out))
