import sys; sys.path.insert(0,".")
import ortho as O, numpy as np
f=lambda X:O.Pinv(X); X0=f([[0,0,0]])[0]; M=np.stack([f([e])[0]-X0 for e in np.eye(3)],1); inv=lambda p:np.linalg.solve(M,np.asarray(p,float)-X0)
o,U,V,N=O.repere("colonne")
G=dict(E=[(-365,-267.1),(-360,-268),(-355,-270),(-350,-274),(-345,-279.3),(-340,-284.7),(-337,-288),(-335.3,-290.5),(-334,-292.3)],D=[(-360,-268.2),(-355,-269.8),(-350,-272),(-345,-275.2),(-340,-279.3),(-335,-283.2),(-332,-286),(-329,-289),(-327,-290.9)],A=[(-345,-271.5),(-340,-275.5),(-335,-280.3),(-330,-284.8),(-328,-286.8),(-326,-288.5)])
R=dict(E=[(-317.5,-292.6),(-315.5,-290.8),(-313,-288.3),(-310,-285.3),(-305,-281.8),(-300,-278),(-295,-274.6),(-290,-271.5),(-285,-269.6),(-280,-268)],D=[(-307,-290.8),(-305,-289),(-302,-286.3),(-300,-284.5),(-297,-281.5),(-295,-279.5),(-290,-275),(-285,-271),(-280,-268.7)],A=[(-308,-289.5),(-306,-287.7),(-304.5,-286)])
F=dict(E=[(-330,-293),(-322,-293)],D=[(-322,-291.4),(-312,-291.4)],A=[(-320,-290.3),(-312,-290.3)])
def leve(k,q,n0,vb,t,m0=-1.5):
    q=np.array(q,float); c=inv(O.C[k][:3]); X=O.H_de("colonne",q[:,0],q[:,1],m0); d=X-c; cn=(c-o)@N*25.4; dn=d@N*25.4; cv=(c-o)@V*25.4; dv=d@V*25.4; cu=(c-o)@U*25.4; du=d@U*25.4
    s=np.ones(len(q))
    for _ in range(60): v=cv+s*dv; n=n0-np.maximum(0,vb-v)*t; s=(n-cn)/dn
    return np.c_[cu+s*du,cv+s*dv,n]
def compare(n0,vb,t,dit=False):
    e=[]
    for J in (G,R):
        P={k:leve(k,J[k],n0,vb,t) for k in J}; g=np.arange(-290,-268,2.)
        L={k:np.interp(g,P[k][np.argsort(P[k][:,1])][:,1],P[k][np.argsort(P[k][:,1])][:,0],left=np.nan,right=np.nan) for k in P}
        for a,b in (("E","D"),("E","A"),("D","A")): x=L[a]-L[b]; e.append(np.nanmean(np.abs(x)) if np.isfinite(x).any() else np.nan)
        if dit: [print("   ",k,np.round(L[k],1)) for k in L]
    P={k:leve(k,F[k],n0,vb,t)[:,1].mean().round(1) for k in F}; return np.round(e,2),P
if __name__=="__main__":
    for n0 in (-1.5,-2.8):
        for vb in (-266,-262):
            for t in (0,.1,.19,.27): x,P=compare(n0,vb,t); print("n0 %.1f vb %g t %.2f"%(n0,vb,t),x,"moy %.2f"%np.nanmean(x),"bas",P)
    print(np.arange(-290,-268,2.)); compare(-2.8,-266,.19,True)
