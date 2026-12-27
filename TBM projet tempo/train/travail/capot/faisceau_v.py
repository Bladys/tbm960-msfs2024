# Ajustement commun de six photos : positions des ouies, des trous ronds et des joints du ventre
from grilles import *
# --- observations : photo -> liste (genre, args, (u,v), (su,sv))
PH={}
PH["N961"]=dict(c=(3000,2000),cote=-1,f=5570,pos=(-420,-5,30),obs=[
 ("tip",(),(5699.2,2015.8),2),("dh",(-1,0),(4697.7,2351.2),(2,6)),("db",(-1,0),(4701.1,2434.5),(2,3)),("db",(-1,1),(4124.3,2445.1),(3,3)),("dh",(-1,1),(4119.5,2362.5),(3,8)),
 ("db",(1,0),(4725.7,2420.1),(2,3)),("cone",("x",-1),5265.8,2),
 ("jr",(-1,2125.8),4226.9,2),("jr",(-1,2221.6),4233.0,2),("jr",(-1,2310.5),4252.5,2),("jf",(-1,2112.1),4751.3,2),("jf",(-1,2201),4755.4,2),("jf",(-1,2245.5),4758.2,2),("jf",(-1,2332.8),4774,2),
 ("ro",(-1,0),4570,2.5),("ro",(-1,1),4506,2.5),("ro",(-1,2),4440,2.5)])
PH["N4MD"]=dict(c=(3000,2000),cote=-1,f=5000,pos=(-380,-5,110),obs=[
 ("tip",(),(5228.9,2250),2),("dh",(-1,0),(4381,2517.7),(2,6)),("db",(-1,0),(4384.8,2589.7),(2,3)),("db",(-1,1),(3913.8,2580.2),(3,3)),
 ("db",(1,0),(4442.4,2587),(2,3)),("dh",(1,0),(4442.4,2524.1),(3,8)),
 ("jr",(-1,2204.4),3938.7,2),("jr",(-1,2326.1),3945,2),("jr",(-1,2378.2),3949.2,2),("jr",(-1,2482.5),3985,2),("jf",(-1,2215.3),4376.3,2),("jf",(-1,2320.5),4379,2),("jf",(-1,2410),4381.6,2),("jf",(-1,2510),4413.2,3),
 ("ro",(-1,0),4261,1.5),("ro",(-1,1),4207.5,1.5),("ro",(-1,2),4154.5,1.5)])
PH["GU"]=dict(c=(2880,1920),cote=1,f=5500,pos=(420,-5,40),obs=[
 ("tip",(),(340,2082.7),2),("dh",(1,0),(1343.9,2360.7),(2,6)),("db",(1,0),(1342.9,2440.5),(2,3)),("db",(1,1),(1886.5,2424.7),(3,3)),("dh",(1,1),(1882.2,2349.9),(3,8)),
 ("db",(-1,0),(1312.2,2429.7),(2,3)),
 ("jr",(1,2023.7),1795.4,2),("jr",(1,2136.6),1792.8,2),("jr",(1,2271.2),1781.5,2),("jr",(1,2336.3),1767.6,3),("jf",(1,2032.4),1260.5,2),("jf",(1,2136.6),1261.4,2),("jf",(1,2258.2),1258.7,2),("jf",(1,2346.7),1256.1,3),
 ("ro",(1,0),1462.0,1.5),("ro",(1,1),1524.6,1.5),("ro",(1,2),1586.8,1.5)])
PH["DFBNV"]=dict(c=(2016,1344),cote=-1,f=9000,pos=(-900,-150,40),obs=[
 ("tip",(),(3768.7,1618.7),2),("dh",(-1,0),(3184.9,1744.7),(2,5)),("db",(-1,0),(3180.5,1783),(2,3)),("db",(-1,1),(2827.8,1751.7),(3,4)),("db",(1,0),(3186.3,1809.1),(2,3)),("db",(1,1),(2836.2,1782.6),(3,3)),
 ("jr",(-1,1527.4),2954.7,2),("jr",(-1,1615.8),2948.8,2),("jf",(-1,1562.7),3254.1,2),("jf",(-1,1645.3),3242.3,2),("jf",(-1,1702.4),3242.9,2),
 ("ro",(-1,0),3119.7,1.5),("ro",(-1,1),3079.7,1.5),("ro",(-1,2),3040.5,1.5),("ri",(-1,0),(3125.4,1734),(1.5,3)),("ri",(-1,1),(3086,1732),(1.5,3)),("ri",(-1,2),(3046.6,1729.7),(1.5,3))])
NOMS=list(PH)
# parametres communs
P0=dict(aro=[-52.8,-57.5,-62.2],ari=[-52.4,-57.1,-61.8],xo=[12.0,12.2,12.4],xi=[7.4,7.5,7.6],h=[.7],jr=[-74.5,-75.5],jf=[-37.6,-38.2])
SIG=dict(aro=[9]*3,ari=[9]*3,xo=[.35]*3,xi=[.35]*3,h=[.3],jr=[5,5],jf=[5,5]); KEYS=list(P0)
def pack(P): return np.concatenate([np.asarray(P[k],float) for k in KEYS])
def unpack(v):
    o={}; i=0
    for k in KEYS: n=len(P0[k]); o[k]=v[i:i+n]; i+=n
    return o,i
al=np.linspace(0,2*np.pi,361); CER=np.stack([10.05*np.cos(al),10.05*np.sin(al),np.full(361,-3.85)],1)
def look(pos,cible=(0,-15,-45.)):
    pos=np.array(pos,float); z=np.array(cible)-pos; z/=np.linalg.norm(z); x=np.cross(z,(0,1.,0)); x/=np.linalg.norm(x); y=np.cross(z,x); R=np.stack([x,y,z]); return Ro.from_matrix(R).as_rotvec(),pos
def cam(v,c): R=Ro.from_rotvec(v[:3]).as_matrix(); return Cam(R,-R@v[3:6],v[6]*1000,c)
YJ=np.linspace(-22.5,8,40)
def joint(k,P,a_ref,v,cte,cm):       # x image du joint a la hauteur image v ; joint : a varie lineairement avec y sur le flanc
    a=P[k][0]+(P[k][1]-P[k][0])*(YJ+5)/-10; Q=cm.p(np.c_[cte*xflanc(a,YJ),YJ,a]); o=np.argsort(Q[:,1]); return float(np.interp(v,Q[o,1],Q[o,0]))
AA=(K.A_AVANT,K.A_ARRIERE)
_CH={(c,i):(np.array([c*.05,K.y_ventre(a),a]),)+tuple(K._charniere(c)) for c in (1,-1) for i,a in enumerate(AA)}
CH={(c,i):charn(c,a) for c in (1,-1) for i,a in enumerate(AA)}
def coinr(c,i,deg): X,p,d=_CH[(c,i)]; q=np.radians(c*deg); w=X-p; return p+w*np.cos(q)+np.cross(d,w)*np.sin(q)+d*(d@w)*(1-np.cos(q))
def resid(v,det=False):
    P,i=unpack(v); r=[]; D=[]
    for n in NOMS:
        h=PH[n]; cv=v[i:i+7]; dg=v[i+7:i+9]; i+=9; cm=cam(cv,h["c"])
        for g,ar,m,s in h["obs"]:
            if g=="tip": q=cm.p((0,0,21.95))[0]; e=q-np.array(m)
            elif g=="dh": q=cm.p(CH[ar])[0]; e=q-np.array(m)
            elif g=="db": q=cm.p(coinr(ar[0],ar[1],K.ouverture(ar[0])+dg[0 if ar[0]>0 else 1]))[0]; e=q-np.array(m)
            elif g=="cone": Q=cm.p(CER); e=np.array([(Q[:,0].min() if ar[1]<0 else Q[:,0].max())-m])
            elif g in("jr","jf"): e=np.array([joint(g,P,None,ar[1],ar[0],cm)-m])
            elif g=="ro": k=ar[1]; x=ar[0]*P["xo"][k]; a=P["aro"][k]; e=np.array([cm.p((x,float(yv(x,a))-P["h"][0]*.5,a))[0][0]-m])
            elif g=="ri": k=ar[1]; x=ar[0]*P["xi"][k]; a=P["ari"][k]; q=cm.p((x,float(yv(x,a))-P["h"][0],a))[0]; e=q-np.array(m)
            s_=np.broadcast_to(np.asarray(s,float),e.shape); r.extend(e/s_); D.append((n,g,ar,np.round(e,1)))
        r.extend(dg/3.0); r.append((np.log(cv[6]*1000/h["f"]))/.5)
    for k in KEYS: r.extend((np.asarray(P[k])-np.asarray(P0[k]))/np.asarray(SIG[k]))
    return (np.array(r),D) if det else np.array(r)
if __name__=="__main__":
    v=list(pack(P0)); xs=[1.0]*len(v)
    for n in NOMS:
        h=PH[n]; rv,pos=look(h["pos"]); v+=list(rv)+list(pos)+[h["f"]/1000,0,0]; xs+=[.05]*3+[30]*3+[1,2,2]
    s=least_squares(resid,np.array(v),x_scale=np.array(xs),loss="soft_l1",max_nfev=400); r,D=resid(s.x,True); P,i=unpack(s.x)
    J=s.jac; cov=np.linalg.pinv(J.T@J); sd=np.sqrt(np.diag(cov)); Ps,_=unpack(sd)
    print("cout",round(s.cost,2),"n",len(r))
    for k in KEYS: print(k,np.round(P[k],2),"+-",np.round(Ps[k],2))
    for n in NOMS: cm=cam(s.x[i:i+7],PH[n]["c"]); print(n,"pos",np.round(cm.O,0),"f",round(cm.f),"d portes",np.round(s.x[i+7:i+9],1)); i+=9; print("   "," ".join("%s%s:%s"%(g,list(a) if a else "",list(e)) for m,g,a,e in D if m==n))
    np.save("faisceau_v.npy",s.x)
