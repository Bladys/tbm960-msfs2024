from mes import *
from scipy.optimize import least_squares
from m_nez import G as GG, D as DD, dligne
V="3l95vt"
def Rv(w):
    t=np.linalg.norm(w); 
    if t<1e-9: return np.eye(3)
    k=w/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(t)*X+(1-math.cos(t))*X@X
def P3(c,u,v,b,x):
    P=ouvre(c,u,v,-45.05-b); O=np.array([c*5.95,-24.0,-45.05]); return O+Rv(np.radians(x[:3]))@(P-O)+x[3:6]
pj=lambda c,u,v,b,x: proj(V,P3(c,u,v,b,x))[0]
uf=lambda b: K.x_charniere(-45.05-b)-.03
def ligne(c,fu,v,bs,pts,x):   # distance des points photo a la polyligne projetee
    Q=np.array([pj(c,fu(b),v if np.isscalar(v) else v(b),b,x) for b in bs]); r=[]
    for p in np.array(pts,float):
        d=[]
        for q0,q1 in zip(Q[:-1],Q[1:]):
            e=q1-q0; t=np.clip((p-q0)@e/(e@e),0,1); w=p-q0-t*e; d.append((np.linalg.norm(w),np.sign(e[0]*(p-q0)[1]-e[1]*(p-q0)[0])))
        m=min(d); r.append(m[0]*m[1])
    return np.array(r)
BS=np.linspace(0,42,15)
DAT={-1:dict(M=DD,ar=[(149,672),(170,699),(200,735),(230,772),(250,798),(280,836),(300,862),(320,887),(340,912)],cr=[(220,632),(240,660),(260,690),(280,720),(300,748),(320,778),(340,808),(360,838),(375,865)],pi=[(190,688),(220,727),(240,752),(260,778),(280,805),(300,833),(320,858),(340,880)],h=lambda b:.72),
      1:dict(M=GG,ar=[(940,655),(935,675),(930,690),(925,707),(920,722),(915,737),(908,757),(900,778)],cr=[(870,622),(860,663),(855,685),(850,705),(845,725),(840,748),(830,782),(825,808)],pi=[(908.5,672),(905,690),(897,722),(890,748),(880,780),(873,803)],h=lambda b:.58 if b<6 else .40)}
def res(x,c,detail=False,poids=(1,1,1)):
    d=DAT[c]; M=d["M"]; g={}
    g["pin"]=pj(c,0,0,.05,x)-np.array(M["pin"]); g["noir_ext"]=ligne(c,lambda b:0,0,[0,.01],[],x) if 0 else np.array([dligne(p,pj(c,1.2,0,0,x),pj(c,5.9,0,0,x)) for p in M["noir_ext"]])
    g["coin"]=pj(c,uf(.1)-.05,0,.1,x)-np.array(M["coin"]); g["arete"]=ligne(c,uf,0.,BS,d["ar"],x)
    g["crete"]=ligne(c,lambda b:uf(b)-1.45,d["h"],BS[1:],d["cr"],x)*poids[0]; g["pied"]=ligne(c,lambda b:uf(b)-.72,.14,BS[1:],d["pi"],x)*poids[1]
    ut,ub=x[6],x[7]; h=d["h"](2); c0,c1=pj(c,ut,h,2.17,x),pj(c,ub,h,2.17,x); g["crete_av"]=np.array([dligne(p,c0,c1) for p in M["crete"]]); g["coins_cr"]=np.r_[c0-np.array(M["ch"]),c1-np.array(M["cb"])]
    return g if detail else np.concatenate(list(g.values()))
if __name__=="__main__":
    for c in (1,-1):
        s=least_squares(res,[0,0,0,0,0,0,1.5,4.3],args=(c,),loss="soft_l1"); x=s.x
        print("porte",c,"rot x,y,z (deg) %.2f %.2f %.2f"%tuple(x[:3]),"trans %.2f %.2f %.2f"%tuple(x[3:6]),"crete avant u %.2f..%.2f"%tuple(x[6:]))
        for k,v in res(x,c,True).items(): print("    %-9s"%k,np.round(v,1))
