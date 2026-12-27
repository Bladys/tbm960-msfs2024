# palier de charniere interieure : bras de rail externe T700A5755054001 (photo BAS 2150904) replace dans la photo d'usine Alamy 2CCA7TG
import numpy as np, io, contextlib, runpy
from scipy.optimize import least_squares
D="H:/TBM 980/TBM 960/TBM projet tempo/travail/"
with contextlib.redirect_stdout(io.StringIO()): m=runpy.run_path(D+"ail_usine7TG2.py")
P3,sols,rot=m["P3"],m["sols"],m["rot"]; inch=0.0254
C=[((614,516),(362.5,224.5)),((804,515),(403,220.5)),((941,462),(435,206.5)),((1005,486),(448.5,212.5)),((903,557),(423.5,232)),((966,582),(437.5,238)),((861,581),(412,239.5)),
   ((497,504),(337,221)),((396,515),(317,225)),((413,569),(319,239)),((246,526),(286,239)),((158,513),(270,237))]
b=np.array([c[0] for c in C],float); u=np.array([c[1] for c in C],float)
def fitH(b,u):
    A=[];y=[]
    for (X,Y),(U,V) in zip(b/100,u):
        A+=[[X,Y,1,0,0,0,-U*X,-U*Y],[0,0,0,X,Y,1,-V*X,-V*Y]]; y+=[U,V]
    return np.append(np.linalg.lstsq(np.array(A),np.array(y),rcond=None)[0],1).reshape(3,3)
def ap(h,p): q=h@np.array([p[0]/100,p[1]/100,1.]); return q[:2]/q[2]
print("--- essai des deux appariements des trous avant")
for alt in (((246,526),(158,513)),((241,567),(153,555)),((246,526),(153,555)),((241,567),(158,513))):
    bb=b.copy(); bb[-2:]=alt; h=fitH(bb,u); r=np.array([ap(h,p) for p in bb])-u
    print(alt,"rms %.2f px max %.2f"%(np.sqrt((r**2).sum(1).mean()),np.abs(r).max()),"palier ->",np.round(ap(h,(440,449)),1),"rayon exterieur (78 px) : bas ->",np.round(ap(h,(441,487)),1))
b7=b[:10]; u7=u[:10]; h=fitH(b7,u7); r=np.array([ap(h,p) for p in b7])-u7
print("sans les deux trous avant : rms %.2f"%np.sqrt((r**2).sum(1).mean()),"palier ->",np.round(ap(h,(440,449)),1),"bas ->",np.round(ap(h,(441,487)),1)," trous avant prevus :",[np.round(ap(h,p),1).tolist() for p in ((246,526),(241,567),(158,513),(153,555),(113,592),(62,280),(419,307),(427,371))])
# pose du bras : plan |x|=x0, echelle s (m/px), rotation t, translation (a0,z0) ; persp. faible k1,k2 de la photo BAS
def pose(cam,q,P):
    x0,s,t,a0,z0,k1,k2=q; P=np.atleast_2d(P)-np.array([614,516]); w=1+k1*1e-3*P[:,0]+k2*1e-3*P[:,1]; X,Y=(P/w[:,None]).T
    da=(np.cos(t)*X-np.sin(t)*Y)*s; dz=(np.sin(t)*X+np.cos(t)*Y)*s
    return x0,a0-da/inch,z0+dz
def proj(cam,q,P):
    x0,a,z=pose(cam,q,P); return np.array([P3(cam,x0,ai,zi) for ai,zi in zip(a,z)])
res=[]
for best in ((246,526,158,513),(241,567,153,555)):
    bb=b.copy(); bb[-2]=best[:2]; bb[-1]=best[2:]
    for (c,ci,co,pl,cam) in sols:
        for lib in (0,1):
            f=lambda q:np.r_[(proj(cam,q,bb)-u).ravel()/0.7,(q[5]/ (0.10 if lib else 1e-4)),(q[6]/(0.10 if lib else 1e-4))]
            s=least_squares(f,[5.0,0.0007,0.0,-168.,-0.03,0,0],x_scale=[0.05,1e-4,0.1,2,0.02,0.1,0.1])
            q=s.x; e=proj(cam,q,bb)-u; res.append((best,lib,c,ci,pl,q,np.sqrt((e**2).sum(1).mean()),np.abs(e).max()))
for best in ((246,526,158,513),(241,567,153,555)):
    for lib in (0,1):
        S=[r for r in res if r[0]==best and r[1]==lib]
        Q=np.array([r[5] for r in S]); pal=np.array([np.r_[pose(None,r[5],(440,449))[0],np.ravel(pose(None,r[5],(440,449))[1:])] for r in S])
        print("appariement",best,"persp libre" if lib else "photo a plat","rms %.2f..%.2f px"%(min(r[6] for r in S),max(r[6] for r in S)),"max %.1f"%max(r[7] for r in S))
        print("   plan du bras |x| %.3f +-%.3f m   echelle %.3f +-%.3f mm/px  rotation %.1f +-%.1f deg"%(Q[:,0].mean(),np.ptp(Q[:,0])/2,Q[:,1].mean()*1000,np.ptp(Q[:,1])*500,np.degrees(Q[:,2].mean()),np.degrees(np.ptp(Q[:,2])/2)))
        print("   PALIER a %.2f +-%.2f in   Z %.1f +-%.1f mm (positif = sous la peau inferieure de l'aileron)"%(pal[:,1].mean(),np.ptp(pal[:,1])/2,pal[:,2].mean()*1000,np.ptp(pal[:,2])*500))
        for n,p in (("grand trou 1",(614,516)),("grand trou 2",(804,515)),("bout arriere du bras",(1248,500)),("oeil avant sup",(62,280)),("oeil avant inf",(113,592)),("semelle inf sous palier",(440,608))):
            L=np.array([np.ravel(pose(None,r[5],p)[1:]) for r in S]); print("     %-24s a %.2f in  Z %.0f mm"%(n,L[:,0].mean(),L[:,1].mean()*1000))
print("======== |x| du bras impose (l'image seule ne donne pas l'echelle)")
bb=b.copy(); bb[-2]=(241,567); bb[-1]=(153,555)
te=lambda x:-182.0+3.5*(x-5.10)
for x0 in (4.96,4.98,5.00,5.02):
    R=[]
    for (c,ci,co,pl,cam) in sols:
        f=lambda q:np.r_[(proj(cam,np.r_[x0,q],bb)-u).ravel()/0.7,q[4]/0.10,q[5]/0.10]
        s=least_squares(f,[0.0006,0.19,-166.,-0.05,0,0],x_scale=[1e-4,0.1,2,0.02,0.1,0.1]); q=np.r_[x0,s.x]
        e=proj(cam,q,bb)-u; _,a,z=pose(None,q,(440,449))
        d={n:[float(np.ravel(v)[0]) for v in pose(None,q,p)[1:]] for n,p in (("g1",(614,516)),("g2",(804,515)),("fin",(1248,500)),("sup",(62,280)),("inf",(113,592)),("fente av",(495,395)),("v1",(427,371)),("v2",(497,504)),("v3",(396,515)))}
        R.append((np.sqrt((e**2).sum(1).mean()),q[1]*1000,np.degrees(q[2]),a[0],z[0]*1000,d))
    r=np.array([x[:5] for x in R]); 
    print("|x| bras %.2f m : rms %.2f px  echelle %.3f +-%.3f mm/px  rotation %.1f deg  PALIER a %.2f +-%.2f in (%.0f mm devant BF)  Z %.0f +-%.0f mm"%(x0,r[:,0].mean(),r[:,1].mean(),np.ptp(r[:,1])/2,r[:,2].mean(),r[:,3].mean(),np.ptp(r[:,3])/2,(r[:,3].mean()-te(x0))*25.4,r[:,4].mean(),np.ptp(r[:,4])/2))
    sc=r[:,1].mean(); print("    diametres : roulement ext %.0f mm, bague %.0f mm, alesage %.1f mm ; grand trou %.0f mm ; longueur du bras %.0f mm"%(78*sc,50*sc,23.5*sc,128*sc,1190*sc))
    for n in ("g1","g2","fin","sup","inf","fente av","v1","v2","v3"):
        L=np.array([x[5][n] for x in R]); print("      %-9s a %.1f in Z %.0f mm"%(n,L[:,0].mean(),L[:,1].mean()*1000),end=";")
    print()
