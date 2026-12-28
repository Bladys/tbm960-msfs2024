import sys,time,os; V=sys.argv[1] if len(sys.argv)>1 else "0"; sys.argv=["x"]; sys.path[:0]=["refonte/retours_copie8/porte"]; os.environ["SANS"]=""; from cale import *
z=np.array([z_ for z_ in [(-1,0,0)]]); Bq=lambda y,a: B(K.flanc(y,a,1)[0])
G2=[("disque",(200,1730),S(5.12,-136.1,Bq(5.12,-136.1)),1.),("bouton",(521,1515),PP.BOUTON,1.),("bouche",(708,1472),PP.BUSE[1][0],.7),("levier",(300,1625),PP.LEVIER+[.6,0,0],.7),("tirette",(672,1597),PP.TIRETTE[:3,3],.4),("rep haut",(503,523),S(24.9,-130.2),.6)]
P2=np.array([g[2] for g in G2]); U2=np.array([g[1] for g in G2],float); W2=np.array([g[3] for g in G2])
ce=K.C("ceinture_g"); a=np.linspace(-141,-115.6,260); Ce=np.array([K.point(K.flanc(float(K._y_ceinture(np.array([t]))[0]),t,1)[0])[0] for t in a]); uc=np.array([(0,1490),(100,1447),(200,1403),(350,1388),(500,1375),(640,1365),(770,1360)],float)
v=K.verre("vitre_porte"); Jo=K.exterieur(v.a(np.linspace(0,v.longueur_mm,900)[:-1]),11.); uj=np.array([(250,545),(300,648),(400,832),(500,1000),(560,1085),(577,1130),(572,1180),(550,1240),(20,432),(150,440)],float)
R_=K.C("porte_pilote"); Pq=R_.p(np.linspace(0,R_.longueur_mm,900)[:-1]); Pq=Pq[(Pq[:,2]>-124)&(Pq[:,1]>-1)]; up=np.array([(450,330),(500,480),(550,600),(600,740),(670,900),(715,1040),(745,1200),(775,1355)],float)
def d(w,C,u): q=proj(w,C); D=u[:,None]-q[None]; i=(D**2).sum(2).argmin(1); return D[np.arange(len(u)),i]
def res(w): return np.r_[((proj(w,P2)-U2)*W2[:,None]).ravel(),(d(w,Ce,uc)*.6).ravel(),(d(w,Jo,uj)*.6).ravel(),(d(w,Pq,up)*.35).ravel(),(w[7]-585)/40,(w[8]-1290)/40,(w[6]-1600)/300]
def vers_r(R): t=np.arccos(np.clip((np.trace(R)-1)/2,-1,1)); return np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(t)+1e-9)*t
if __name__=="__main__":
    rng=np.random.default_rng(int(V)); L=[]; t0=time.time(); c0=np.array([22.,12,-126])
    while time.time()-t0<35:
        az=np.radians(rng.uniform(-10,75)); el=np.radians(rng.uniform(-10,50)); f=rng.uniform(1000,3000); di=f*24/1100*rng.uniform(.8,1.3); o=c0+di*np.array([-np.cos(az)*np.cos(el),np.sin(el),-np.sin(az)*np.cos(el)]); z=(c0-o)/np.linalg.norm(c0-o); x=np.cross(z,[0,1.,0]); x/=np.linalg.norm(x); y=np.cross(z,x); a=np.radians(rng.uniform(-30,30)); x,y=x*np.cos(a)+y*np.sin(a),y*np.cos(a)-x*np.sin(a)
        try: s=least_squares(res,np.r_[vers_r(np.array([x,y,z])),o,f,585,1290],loss="soft_l1",f_scale=8,x_scale=[.1]*3+[2]*3+[100]*3,max_nfev=60)
        except Exception: continue
        L.append((s.cost,s.x))
    L.sort(key=lambda t:t[0]); print(len(L),[round(float(l[0]),1) for l in L[:6]]); w=L[0][1]; np.save("refonte/retours_copie8/porte/cale3_%s.npy"%V,w); print("oeil H",w[3:6].round(1),"f",w[6:9].round(0))
    for g,e in zip(G2,proj(w,P2)-U2): print("%-10s %6.1f %6.1f"%(g[0],*e))
    for n,C,u in (("ceinture",Ce,uc),("joint glace",Jo,uj),("chant avant",Pq,up)): print(n,np.linalg.norm(d(w,C,u),axis=1).round(0))
