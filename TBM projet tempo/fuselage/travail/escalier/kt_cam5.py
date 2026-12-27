# camera de N330KT recalee avec, en plus, le bord ARRIERE de la baie (la peau vue tout pres de l'appareil)
import sys; sys.path.insert(0,".")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import kt_cam as Z; from kt_cam import *; from kt_cam3 import pd, rayd
Z.proj=pd
ar=P[P[:,2]<-213]; ar=ar[np.argsort(ar[:,1])]; ya=np.linspace(-14,31,91); BAR=np.stack([np.interp(ya,ar[:,1],ar[:,0]),ya,np.interp(ya,ar[:,1],ar[:,2])],1)
UA=np.array([(1811,0),(1784.7,126.7),(1763,253),(1746.7,373),(1734.7,440),(1726.7,506),(1716.7,573),(1708,607),(1701,673),(1693,760),(1683,860),(1676,920)])
def ecarts(q,B3,U):
    B=pd(q,B3); o=[]
    for u in U:
        d=B-u; i=int(np.argmin((d**2).sum(1))); i=min(max(i,0),len(B)-2); best=9e9
        for j in (max(i-1,0),i):
            a,b=B[j],B[j+1]; t=b-a; l=np.hypot(*t)+1e-9; e=((u-a)[0]*t[1]-(u-a)[1]*t[0])/l; best=e if abs(e)<abs(best) else best
        o.append(best)
    return np.array(o)
vis=A0+.54*T
PTS={"S":(H(*s_,.49),cr(455,981),1.5),"vis":(H(*vis,.49),cr(945,598),1.5),"R1":(np.array([-22.7,20.75,-158.95]),(1177,316),12.),"R2":(np.array([-22.7,20.05,-182.95]),(1460,300),12.)}
def fit(sb=4.,sa=8.,f0=1600,sf=300,sk=.04,sans=(),pts=PTS):
    def r_(q):
        r=[ecarts(q,BORD,UB)/sb,ecarts(q,BAR,UA)/sa,Z.tubebas(q)/2.,((q[7]-950)/15,(q[8]-607)/25,(q[6]-f0)/sf,q[9]/sk)]
        for n,(X,u,w) in pts.items():
            if n not in sans: r.append((pd(q,X)[0]-u)/w)
        return np.concatenate([np.ravel(x) for x in r])
    best=None
    for cx,ca,cy,az in itertools.product((30,36,44),(-232,-245,-260),(12,18),(60,75)):
        q0=np.r_[cx,cy,ca,np.radians(az),-.12,0,f0,950,607,0]
        try: r=least_squares(r_,q0,loss="soft_l1",max_nfev=500,x_scale=np.r_[10,10,10,.1,.1,.1,300,30,30,.05])
        except Exception as x: continue
        if best is None or r.cost<best.cost: best=r
    q=best.x; print("cout %.2f"%best.cost,"camera",np.round(q[:3],1),"az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f k1 %.3f"%(*np.degrees(q[3:6]),*q[6:])); print("   bord av",np.round(ecarts(q,BORD,UB),1).tolist()); print("   bord ar",np.round(ecarts(q,BAR,UA),1).tolist(),"tube bas",np.round(Z.tubebas(q),1).tolist()); print("   ",{n:np.round(pd(q,X)[0]-u,1).tolist() for n,(X,u,w) in pts.items()}); return q
def tri(p,u,q):
    o1,d1=rayon(p); o2,d2=rayd(q,cr(*u)); n=np.cross(d1,d2); M=np.stack([d1,-d2,n],1); t=np.linalg.solve(M,o2-o1); return (o1+t[0]*d1+o2+t[1]*d2)/2,abs(t[2])*np.linalg.norm(n)
def plan(X,psi=3.64,x0=24.2,a0=-197.06):
    c,s=np.cos(np.radians(psi)),np.sin(np.radians(psi)); return np.array([x0+(X[0]-x0)*c+(X[2]-a0)*s,X[1],(X[0]-x0)*s-(X[2]-a0)*c])
CO={"P (face de bague)":((982.5,157),(1279,528)),"K tete":((629,1047.5),(882,1240)),"K2 tete":((810,1225),(1113,1365)),"S tete":((328,655),(455,981)),"b":((743,1368),(1157.5,1450)),"c":((678,1373),(1070,1457.5)),"d":((725,1540),(1155,1577.5)),"crochet":((860,1378),(1217,1490))}
if __name__=="__main__":
    print("bord arriere : a",np.round(BAR[[0,20,40,60,90],2],1),"x",np.round(BAR[[0,20,40,60,90],0],1))
    for nom,kw in (("tout",{}),("sans hublots",dict(sans=("R1","R2"))),("f libre",dict(sf=900)),("bord av serre",dict(sb=2.)),("sans rampe",dict(sans=("S","vis"))),("k1 libre",dict(sk=.2))):
        print("==",nom); q=fit(**kw); np.save("cam_kt5_%s.npy"%nom.replace(" ","_"),q)
        for n,(p,u) in CO.items():
            X,e=tri(p,u,q); Y=plan(X); print("     %-18s H (%.2f;%.2f;%.2f)  plan s %.2f y %.2f z %.2f   ecart des rayons %.2f"%(n,*X,*Y,e))
