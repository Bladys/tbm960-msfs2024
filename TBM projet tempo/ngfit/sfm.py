import numpy as np
from lm import least_squares
F0=2425.0; CX,CY=1920.,1080.
g="""a38 2814 2104 17271;a41 2880 2112 17397;a44 1084 2036 15678;a47 540 2012 15267;a48 3346 1586 10400;a56 3184 1380 7462;a58 2688 2024 16103;a60 3118 2036 16441;a61 2506 2064 16569;a65 694 2048 15719;a67 828 1992 14987;a70 3252 2044 16601;a71 3012 1918 14741;a72 970 2060 15999;a73 2588 1962 15190;a74 3074 1954 15281;a77 2558 1946 14987;a79 2408 2096 16977;a83 2742 1278 5660;a87 950 1626 9836;a89 1558 2076 16373;a91 1440 2064 16175;a92 3192 1914 14779;a94 3334 1894 14559;a95 3094 1688 11637;a98 3734 2084 17366;a101 840 1938 14204;a103 2474 1804 12991;a106 1262 2060 16083;a107 1014 1870 13300;a108 804 1456 7387;a109 1554 1870 13528;a110 2408 1914 14501;a111 2368 1436 7801;a114 3008 1290 6016;a120 1234 1946 14430;a121 3682 1388 7859;a122 2680 1800 12994;a123 994 1808 12427;a125 2892 1808 13123;a126 3402 2024 16316;a129 2738 1834 13468;a130 654 1858 13072;a132 1132 1870 13286;a133 1688 2108 16827;a135 524 1946 14290;a136 398 2100 16404;a138 3220 1756 12630;a139 3552 2104 17508;a140 3540 1954 15502;a147 3240 1282 6222;a150 366 1780 11857;a155 1436 1882 13621;a156 3146 1440 8263;a161 1716 1630 10233;a163 1732 1804 12665;a164 2814 1812 13208;a165 414 1950 14307;a166 454 1622 9723;a167 220 1962 14539;a168 1346 1578 9264;a169 3086 1298 6186"""
G=np.array([[float(x) for x in s.split()[1:]] for s in g.split(';')]); G[:,2]/=1e4
# robust plane fit in inverse depth to drop non-ground
A=np.c_[(G[:,0]-CX)/F0,(G[:,1]-CY)/F0,np.ones(len(G))]
w=np.ones(len(G))
for _ in range(30):
    p=np.linalg.lstsq(A*w[:,None],G[:,2]*w,rcond=None)[0]; r=A@p-G[:,2]; w=1/np.maximum(1,abs(r)/0.006)
keep=abs(r)<0.03
print('ground plane coef',p,'rms',np.std(r[keep]),'kept',keep.sum(),'of',len(G)); G=G[keep]
def rot(v):
    th=np.linalg.norm(v)+1e-15; k=v/th; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
B=np.array([[0,1,0],[0,0,-1],[-1,0,0.]])  # world->cam when looking aft: cam x = +y(left of ac = image right), cam y = -z, cam z = -x
def unpack(p): return p[:3],rot(p[3:6])@B,p[6],p[7],p[8]
def proj(P,p):
    C,R,f,_,_=unpack(p); q=(np.atleast_2d(P)-C)@R.T; return np.c_[f*q[:,0]/q[:,2]+CX,f*q[:,1]/q[:,2]+CY],q[:,2]
def tyre(D,W,rim,c,zmin=0,n=2.6,yaw=0):
    H=D/2-rim; Rm=D/2-H/2
    s=np.linspace(0,2*np.pi,72,endpoint=False); y=W/2*np.sign(np.cos(s))*abs(np.cos(s))**(2/n); r=Rm+H/2*np.sign(np.sin(s))*abs(np.sin(s))**(2/n)
    a=np.linspace(0,2*np.pi,180,endpoint=False); aa,ss=np.meshgrid(a,np.arange(72)); yy=y[ss]; rr=r[ss]
    X=rr*np.cos(aa); Y=yy; Z=rr*np.sin(aa); X,Y=X*np.cos(yaw)-Y*np.sin(yaw),X*np.sin(yaw)+Y*np.cos(yaw)
    P=np.c_[(X+c[0]).ravel(),(Y+c[1]).ravel(),(Z+c[2]).ravel()]; return P[P[:,2]>=zmin]
def ext(P,p):
    uv,z=proj(P,p); return uv[:,0].min(),uv[:,0].max(),uv[:,1].min(),uv[:,1].max()
T,WB=3.87,2.914
RM=np.array([4425,4299,4313,4379,4385,4369]).mean()/1e4; LM=np.array([4723,4585,4728,4853,4598]).mean()/1e4
def model(p,full=False):
    C,R,f,al,be=unpack(p); D,W,zN,zM,yaw,DM=p[9:15]; r=[];lab=[]
    def add(v,s,n): r.append(v/s); lab.append((n,v))
    yi=T/2-0.056
    uv,z=proj([[-WB,-yi,zM],[-WB,yi,zM]],p)
    add(uv[0,0]-869.5,3,'mainR u');add(uv[0,1]-1134,3,'mainR v');add(uv[1,0]-3144.5,3,'mainL u');add(uv[1,1]-1049.5,3,'mainL v')
    add(al*RM+be-1/(z[0]-0.05),0.006,'mainR rho');add(al*LM+be-1/(z[1]-0.05),0.006,'mainL rho')
    for sgn,top,bot in((-1,1007,1260),(1,915,1175)):
        e=ext(tyre(DM,0.14,0.105,(-WB,sgn*T/2,zM)),p); add(e[2]-top,4,'main top'+str(sgn)); add(e[3]-bot,5,'main bot'+str(sgn))
    e=ext(tyre(D,W,0.0635,(0,0,zN),yaw=yaw),p)
    add(e[0]-1843,3,'nose left');add(e[1]-2179,3,'nose right');add(e[2]-1183.5,3,'nose top');add(e[3]-2098,5,'nose bot')
    # ground depth
    d=np.c_[(G[:,0]-CX)/f,(G[:,1]-CY)/f,np.ones(len(G))]@R  # world dir, cam z=1
    rho=-d[:,2]/C[2]
    # sfm rho refers to z-depth in cam frame with its own f (rays scaled) : z-depth unaffected
    q=al*G[:,2]+be-rho; r+=list(q/0.02); 
    # crown points on tyre
    for u,v,h in((2072,1459,1.857),(2083,1678,1.915),(2116,1601,1.888)):
        zc=1/(al*h+be); P=C+R.T@np.array([(u-CX)/f*zc,(v-CY)/f*zc,zc]); add(np.hypot(P[0],P[2]-zN)-D/2*0.995,0.004,'crown')
    # weak priors
    add(DM-0.4547,0.008,'DM prior'); add(zM-0.208,0.01,'zM prior'); add(D-0.361,0.02,'D prior'); add(W-0.126,0.01,'W prior'); add(zN-0.165,0.012,'zN prior'); add(yaw,0.1,'yaw'); add(f-2425,150,'f prior')
    return (np.array(r),lab,q) if full else np.array(r)
best=None
for f0 in(2300,2450,2700):
    p0=np.r_[1.0,0,0.5,0.07,0,0,f0,0.62,0.0,0.361,0.126,0.165,0.208,0,0.455]
    s=least_squares(model,p0,x_scale=np.r_[.1,.1,.1,.02,.02,.02,50,.05,.05,.01,.01,.01,.01,.05,.01],loss='soft_l1',max_nfev=400)
    if best is None or s.cost<best.cost: best=s
    print(f0,s.cost,s.nfev)
p=best.x; np.save('sfm_p.npy',p); r,lab,q=model(p,True)
print('C',p[:3].round(3),'rotdeg',np.degrees(p[3:6]).round(2),'f %.0f al %.4f be %.4f'%tuple(p[6:9])); print('D %.4f W %.4f zN %.4f zM %.4f yaw %.2fdeg DM %.4f'%(p[9],p[10],p[11],p[12],np.degrees(p[13]),p[14]))
for n,v in lab: print('  %-12s %8.3f'%(n,v))
print('ground rho rms',q.std())
