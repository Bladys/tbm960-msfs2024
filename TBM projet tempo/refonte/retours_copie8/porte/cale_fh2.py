# cale_fh.py <graine> : camera de la photo F-HAHF (refs/01) dans le repere de la porte ; pixels de l'image reduite a 1449 x 2576
import sys,time; V=sys.argv[1] if len(sys.argv)>1 else "0"; src=open("refonte/retours_copie8/porte/cale3.py",encoding="utf-8").read(); exec(src[src.index("sys.argv=[") if False else 0:src.index("G2=[")].replace('V=sys.argv[1] if len(sys.argv)>1 else "0"; ','')); 
h=lambda *L:np.array([(290+.24*x,960+.24*y) for x,y in L],float); mo=lambda *L:np.array([(370+.23333*x,580+.23333*y) for x,y in L],float); ba=lambda *L:np.array([(350+.25*x,1250+.25*y) for x,y in L],float)
G2=[("levier",h((392,890))[0],PP.LEVIER+[.3,0,0],.8),("bouton",h((795,915))[0],PP.BOUTON,1.),("bouche",h((1172,1032))[0],PP.BUSE[1][0],.6)]
P2=np.array([g[2] for g in G2]); U2=np.array([g[1] for g in G2]); W2=np.array([g[3] for g in G2])
a=np.linspace(-142.5,-115.6,300); Ce=np.array([K.point(K.flanc(float(K._y_ceinture(np.array([t]))[0]),t,1)[0])[0] for t in a]); v=K.verre("vitre_porte"); Jo=K.exterieur(v.a(np.linspace(0,v.longueur_mm,900)[:-1]),11.); c=K.C("vitre_porte"); Ou=K.point(c.a(np.linspace(0,c.longueur_mm,900)[:-1]))
R_=K.C("porte_pilote"); q=R_.p(np.linspace(0,R_.longueur_mm,1400)[:-1]); Pq=K.point(K.vers_carte(np.asarray(q))[0]) if np.asarray(q).shape[-1]==3 else K.point(q)
tj=lambda *L:np.array([(230+x/1.1,160+y/1.1) for x,y in L],float)
C_=[("haut porte",Pq,tj((130,26),(170,26),(215,70),(270,130),(312,190),(320,260)),.7),("joint haut",Jo,tj((75,228),(125,275),(148,310),(160,370),(183,500)),.8),("ceinture",Ce,h((60,105),(280,180),(560,390),(800,590),(940,710),(1050,770),(1250,785)),.8),("joint",Jo,mo((38,0),(120,500),(200,850),(290,1200),(360,1480),(410,1680),(415,1850)),.8),("ouverture",Ou,h((430,60),(640,260),(900,510)),.5),
    ("bord av",Pq[(Pq[:,2]>-129)],np.r_[mo((665,0),(720,650),(812,1600),(850,1900)),ba((975,850),(1085,1400))],.4),("bord ar",Pq[(Pq[:,2]<-127)],np.r_[h((60,440),(150,830),(265,1330)),ba((440,1150),(700,1450),(950,1720))],.5)]
def d(w,C,u): q=proj(w,C); D=u[:,None]-q[None]; i=(D**2).sum(2).argmin(1); return D[np.arange(len(u)),i]
def res(w): return np.r_[((proj(w,P2)-U2)*W2[:,None]).ravel(),*[(d(w,C,u)*p).ravel() for _,C,u,p in C_],(w[7]-725)/350,(w[8]-1288)/600,(w[6]-2600)/900]
def vers_r(R): t=np.arccos(np.clip((np.trace(R)-1)/2,-1,1)); return np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(t)+1e-9)*t
if __name__=="__main__":
    rng=np.random.default_rng(int(V)); L=[]; t0=time.time(); c0=np.array([22.,12,-128])
    while time.time()-t0<45:
        az=np.radians(rng.uniform(10,80)); el=np.radians(rng.uniform(-25,25)); f=rng.uniform(1500,6000); di=f*45/1300*rng.uniform(.8,1.3); o=c0+di*np.array([-np.cos(az)*np.cos(el),np.sin(el),-np.sin(az)*np.cos(el)]); z=(c0-o)/np.linalg.norm(c0-o); x=np.cross(z,[0,1.,0]); x/=np.linalg.norm(x); y=np.cross(z,x); an=np.radians(rng.uniform(-25,25)); x,y=x*np.cos(an)+y*np.sin(an),y*np.cos(an)-x*np.sin(an)
        o=o-z*0; w0=np.r_[vers_r(np.array([x,y,z])),o,f,725,1288]
        try: s=least_squares(res,w0,loss="soft_l1",f_scale=8,x_scale=[.1]*3+[3]*3+[100]*3,max_nfev=80)
        except Exception as e: continue
        L.append((s.cost,s.x))
    L.sort(key=lambda t:t[0]); print(len(L),[round(float(l[0]),1) for l in L[:6]]); w=L[0][1]; np.save("refonte/retours_copie8/porte/calefh2_%s.npy"%V,w); print("oeil H",w[3:6].round(1),"f",w[6:9].round(0))
    for g,e in zip(G2,proj(w,P2)-U2): print("%-10s %6.1f %6.1f"%(g[0],*e))
    for n,C,u,_ in C_: print(n,np.linalg.norm(d(w,C,u),axis=1).round(0))
