# Calage des images de la video (t = 407 a 413,6 s) directement dans le repere du nez H, sur les pieces dont la position est fixee par cotes_train.py.
# Sortie : cale2.npz (cameras, points) ; les points libres (gaine, vis, colliers) sont triangules.
import sys, math, numpy as np
from scipy.optimize import least_squares
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,SP+"/train/src"); sys.dont_write_bytecode=True
import cotes_train as K
L=open(SP+"/ngfit/well/tracks.txt").read().split("\n"); T=[float(x) for x in L[0].split()[1].split(",")]
FR=[407.06,407.2,407.6,409.0,410.0,411.0,412.0,412.7,413.14,413.34,413.64]
FR=[f for f in FR if f in T]; fi=[T.index(f) for f in FR]; obs={}
for l in L[1:]:
    w=l.split()
    if len(w)<3: continue
    o=[None if s=="-" else tuple(float(v) for v in s.split(",")) for s in w[1:]]
    if sum(o[i] is not None for i in fi if i<len(o))>=2: obs[w[0]]=[o[i] if i<len(o) else None for i in fi]
SAUTE={"gap","gr3","gr6","gr9","dS1","dS2","dRc","dSl","eyeB","hinL2"}
N=[n for n in obs if n not in SAUTE]; ix={n:i for i,n in enumerate(N)}; ci,pi,uv=[],[],[]
for n in N:
    for k,o in enumerate(obs[n]):
        if o: ci.append(k); pi.append(ix[n]); uv.append(o)
ci,pi,uv=np.array(ci),np.array(pi),np.array(uv); nc,npt=len(FR),len(N)
def rots(V):
    th=np.linalg.norm(V,axis=1)+1e-15; k=V/th[:,None]; M=np.zeros((len(V),3,3)); M[:,0,1]=-k[:,2];M[:,0,2]=k[:,1];M[:,1,0]=k[:,2];M[:,1,2]=-k[:,0];M[:,2,0]=-k[:,1];M[:,2,1]=k[:,0]
    s=np.sin(th)[:,None,None]; c=(1-np.cos(th))[:,None,None]; return np.eye(3)[None]+s*M+c*(M@M)
# camera qui regarde vers l'avant : axe x image = -x avion ... vue de l'arriere : droite image = droite avion (-x) ; y image = -y ; z = +a
Bb=np.array([[-1.,0,0],[0,-1,0],[0,0,1]])
def proj(cam,X,I,ci):
    R=rots(cam[:,3:])@Bb; P=np.einsum("kij,kj->ki",R[ci],X-cam[ci,:3]); z=np.where(P[:,2]>.05,P[:,2],.05); x=P[:,:2]/z[:,None]; r2=(x*x).sum(1); return np.array([960,540])+I[0]*x*(1+I[1]*r2+I[2]*r2*r2)[:,None]
t=lambda *q: np.array(K.t(*q)); V0,V1=np.array(K.AXE_VERIN),np.array(K.VERIN_AR)
AO={c:K._pt(K.m_porte(c,K.ouverture(c)),K.accroche(c)) for c in (1,-1)}; LV={c:K.bout_manivelle(c,0.) for c in (1,-1)}
R0,R1=np.array(K.RELAIS["a"]),np.array(K.RESSORT["trou"])
PT={"gold":(t(-3.8,22.1,1.5),.5),"aaC":(t(2.0,14.32,-4.93),.3),"lvE":(LV[-1],.7),"lvB":(np.array([-1.55,-15.6,-69.6]),.7),"rLp":(LV[1],.7),"clv1":(AO[-1],.7),"rLb":(AO[1],.7),"eye":(V1,.8)}
YY=lambda a:K.y_ventre(a)
def ligne(X,p,q): d=(q-p)/np.linalg.norm(q-p); v=X-p; return v-(v@d)*d
PENTE=[0.,0.]
def con(X):
    r=[]; g=lambda n:X[ix[n]]
    for n,(p,s) in PT.items():
        if n in ix: r.append((g(n)-p)/s)
    for n in ("pA1","pA2","pA3","pA4","pB1","pB2","pB3","pB4"):
        q=np.array(K.h(*g(n))); r.append([(math.hypot(q[0],q[2])-1.85)/.08])
    for a,b in (("pA1","pA2"),("pA4","pA3"),("pB1","pB2"),("pB4","pB3")): p,q=np.array(K.h(*g(a))),np.array(K.h(*g(b))); r.append([(p[1]-q[1])/.2,(p[0]+q[0])/.5])
    for a,b,y in (("aa1","aa2",17.95),("aa3","aa4",16.45)):
        p,q=np.array(K.h(*g(a))),np.array(K.h(*g(b))); r.append([(p[1]-y)/.3,(q[1]-y)/.3,(p[2]+2.55)/.3,(q[2]+2.55)/.3,((p[0]+q[0])/2-.52)/.4])
    for n in ix:
        if n.startswith("hR") or n.startswith("rv"): X_=g(n); a=float(np.clip(X_[2],-100,-40)); r.append([(X_[0]+K.x_charniere(a)+.10)/.15,(X_[1]-YY(a)-.75)/.25])
        if n.startswith("hinL"): X_=g(n); a=float(np.clip(X_[2],-100,-40)); r.append([(X_[0]-K.x_charniere(a)-.10)/.2,(X_[1]-YY(a)-.75)/.3])
        if n.startswith("gr"): r.append([(g(n)[1]+54.-PENTE[0]*(g(n)[2]+46.3)-PENTE[1]*g(n)[0])/.5])
        if n in("tubL","tubR"): r.append([(g(n)[1]+15.6)/.7,(g(n)[2]+69.7)/.7])
    r.append(ligne(g("rRt"),g("lvE"),g("clv1"))/.2); r.append(ligne(g("rRb"),g("lvE"),g("clv1"))/.2); r.append(ligne(g("rLt"),g("rLp"),g("rLb"))/.25)
    for n in("rod1","rod2"): r.append(ligne(g(n),V0,V1)/.5)
    if "capW" in ix: r.append(ligne(g("capW"),R0,R1)/.7)
    return np.concatenate([np.ravel(v) for v in r])
def dep(q):
    PENTE[:]=[q[-5],q[-4]]; return q[:6*nc].reshape(nc,6),q[6*nc:6*nc+3*npt].reshape(npt,3),q[-3:]
def res(q,sig=2.):
    cam,X,I=dep(q); e=(proj(cam,X[pi],I,ci)-uv)/sig; m=1/np.sqrt(np.sqrt(1+(e*e).sum(1))); d=np.diff(cam,axis=0); dt=np.diff(FR)
    return np.concatenate([(e*m[:,None]).ravel(),con(X),np.array([PENTE[0]/.05,PENTE[1]/.02,(I[0]-850)/80,(I[1]+.28)/.05,(I[2]-.07)/.03]),(d[:,:3]/dt[:,None]).ravel()/8.,(d[:,3:]/dt[:,None]).ravel()/1.,((X+[0,20,65])/60).ravel()])
if __name__=="__main__":
    Z=np.load(SP+"/ngfit/well/con2_rep.npz"); q0=Z["q"]; U=14.2; c0=q0[:66].reshape(11,6); NN=list(Z["N"]); X0=Z["X"]
    conv=lambda p: np.array([p[1]*U,-54+p[2]*U,-46.3+p[0]*U])
    cam=np.zeros((nc,6))
    Bc=np.array([[0,-1,0],[0,0,-1],[1,0,0.]]); A=np.array([[0,1,0],[0,0,1],[1,0,0.]])     # H = A * con2
    for k in range(nc):
        cam[k,:3]=conv(c0[k,:3]); R=rots(c0[k:k+1,3:])[0]@Bc@A.T@Bb.T; w=np.arccos(np.clip((np.trace(R)-1)/2,-1,1)); cam[k,3:]=w/(2*np.sin(w))*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
    X=np.zeros((npt,3)); R=rots(cam[:,3:])@Bb; I0=np.array([830.,-.28,.07])
    for n in N:
        if n in NN: X[ix[n]]=conv(X0[NN.index(n)])
        else:
            k=next(k for k,o in enumerate(obs[n]) if o); u=(np.array(obs[n][k])-[960,540])/I0[0]; d=R[k].T@np.r_[u,1]; X[ix[n]]=cam[k,:3]+d/np.linalg.norm(d)*14
        if n in PT: X[ix[n]]=PT[n][0]
    q=np.r_[cam.ravel(),X.ravel(),[0.,0.],I0]
    sp=np.ones((1,1))
    from scipy.sparse import lil_matrix
    for sig in (8.,3.,1.5):
        s=least_squares(res,q,args=(sig,),x_scale=np.r_[np.tile([.5,.5,.5,.03,.03,.03],nc),np.ones(3*npt)*.5,[.01,.01,30,.03,.02]],method="trf",max_nfev=40); q=s.x; cam,X,I=dep(q); e=np.linalg.norm(proj(cam,X[pi],I,ci)-uv,axis=1); print("sig",sig,"cout %.1f"%s.cost,"mediane %.2f px"%np.median(e),"I",I.round(3),"pente du sol",np.round(PENTE,4))
    J=s.jac; C=np.linalg.pinv(J.T@J); sd=np.sqrt(np.diag(C))[6*nc:6*nc+3*npt].reshape(npt,3)
    np.savez(SP+"/train/travail/soute/outils/cale2.npz",q=q,N=np.array(N),FR=np.array(FR),sd=sd)
    print("cameras (x,y,a)"); print(np.c_[FR,cam].round(3))
    for n in N: m=pi==ix[n]; print("%-6s %7.2f %7.2f %7.2f  +- %.2f %.2f %.2f   ecart image %.1f px"%(n,*X[ix[n]],*sd[ix[n]],np.sqrt((e[m]**2).mean())))
