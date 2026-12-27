import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
J=json.load(open(sys.argv[2]+"/top.json")); W=(4724,2657); num=lambda d: np.array([(float(k),v) for k,v in d.items() if v==v])
LE,TE,D,Gc,H=[num(J[k]) for k in ("LE","TE","D","G","H")]; TEd=TE[TE[:,0]>3100]
def pj(c,X):          # c : X0, H, A0, f, rx, ry, rz (deg) ; regarde vers le bas, nez de l'avion en haut de l'image, aile gauche (x>0) a gauche
    X=np.asarray(X,float).reshape(-1,3); q=X-np.array([c[0],c[1],c[2]]); R=Ro.from_euler("xyz",c[4:7],degrees=True).as_matrix(); u=np.stack([-q[:,0],-q[:,2],-q[:,1]],1)@R.T; return np.stack([W[0]/2+c[3]*u[:,0]/u[:,2],W[1]/2+c[3]*u[:,1]/u[:,2]],1)
M=np.array([-1,1,1.])
xs=np.linspace(28,232,103); LEP=S.brut(xs[:,None],np.linspace(-.3,.3,61)[None]); TEP=S.brut(np.linspace(130,232,52),-1.0)
qw=np.linspace(240,QS:=float(S.Q_SOMMET),105); tw=np.linspace(-1,1,161); WP=S.brut(qw[:,None],tw[None])
def contourx(I,Y,sg):      # extremum en x pour une ligne image y donnee : courbes a tau constant
    out=[]
    for j in range(I.shape[1]):
        a,b=I[:,j,1],I[:,j,0]; o=np.argsort(a); out.append(np.interp(Y,a[o],b[o],left=-1e9*sg,right=-1e9*sg))
    return np.max(out,0) if sg>0 else np.min(out,0)
def prev(c,sg):
    mir=M if sg>0 else 1.0            # sg>0 : cote droit de l'image = aile droite
    I=pj(c,(LEP*mir).reshape(-1,3)).reshape(LEP.shape[:2]+(2,)); k=I[...,1].argmin(1); L=I[np.arange(len(I)),k]; o=np.argsort(L[:,0]); return L[o]
def res(c,det=False):
    r=[]; Ld,Lg=prev(c,1),prev(c,-1); md=LE[:,0]>2362; r.append((np.interp(LE[md,0],Ld[:,0],Ld[:,1])-LE[md,1])/.4); r.append((np.interp(LE[~md,0],Lg[:,0],Lg[:,1])-LE[~md,1])/.4)
    T=pj(c,TEP*M); o=np.argsort(T[:,0]); r.append((np.interp(TEd[:,0],T[o,0],T[o,1])-TEd[:,1])/2)
    b=S.brut(230.7,0.0); r.append([(pj(c,b*M)[0,0]-3680)/1.,(pj(c,b)[0,0]-1040)/1.])
    I=pj(c,(WP*M).reshape(-1,3)).reshape(WP.shape[:2]+(2,)); Y=D[(D[:,0]>1140)&(D[:,0]<1196)]; r.append((contourx(I,Y[:,0],1)-Y[:,1])/1.5)
    I=pj(c,WP.reshape(-1,3)).reshape(WP.shape[:2]+(2,)); Y=Gc[(Gc[:,0]>1140)&(Gc[:,0]<1196)]; r.append((contourx(I,Y[:,0],-1)-Y[:,1])/1.5)
    r.append(np.array([c[0]/3,c[4]/1,c[5]/1,c[6]/1]))
    if det:
        for n,a in zip("BA droit,BA gauche,BF droit,boudin,winglet droit,winglet gauche,prior".split(","),r): print("%-14s"%n,np.round(a,1))
    return np.concatenate([np.ravel(a) for a in r])
if __name__=="__main__":
    best=None
    for D0 in (900,1700,4000):
        q=least_squares(res,[0,D0,-199,D0/.17477,0,0,0],x_scale=[1,200,5,1200,.2,.2,.2],loss="soft_l1",max_nfev=500); print(D0,"cout %.1f"%q.cost,np.round(q.x,3))
        if best is None or q.cost<best.cost: best=q
    c=best.x; res(c,True); json.dump(c.tolist(),open(sys.argv[2]+"/topcam.json","w"))
