# camera fit on the TBM 900 thumbnail: baggage opening = plane, door = plane turned about the hinge
import numpy as np
c=np.array([640.,360.])
def line(p,q): return np.cross([*p,1.],[*q,1.])
def inter(a,b):
    v=np.cross(a,b); return v[:2]/v[2]
def solve(f=None,j=0.0,rng=None,show=False,Wreal=0.42):
    n=lambda s=0.6:(rng.normal(0,s,2)*j if rng is not None else np.zeros(2))
    # opening (outer edge of the frame lip)
    L=line(np.array([840,225])+n(),np.array([844.5,400])+n()); R=line(np.array([1024.3,220])+n(),np.array([1038.6,400])+n())
    T=line(np.array([875,190.6])+n(),np.array([990,187.5])+n()); B=line(np.array([870,430])+n(),np.array([1010,430.3])+n())
    # open door (outer edge of the seal)
    DL=line(np.array([849,0])+n(),np.array([842,155])+n()); DR=line(np.array([1051,0])+n(),np.array([1024,160])+n())
    V1=inter(L,R); VX=inter(T,B); VD=inter(DL,DR)
    if f is None:
        g=-np.dot(V1-c,VX-c); f=np.sqrt(g) if g>0 else 1000.
        f=min(max(f,850),1300)
    dirv=lambda V:np.array([V[0]-c[0],V[1]-c[1],f])/np.linalg.norm([V[0]-c[0],V[1]-c[1],f])
    up=dirv(V1); up=up if up[1]<0 else -up          # up along the opening
    dd=dirv(VD); dd=dd if dd[1]<0 else -dd           # hinge -> free edge of the open door
    phi=np.degrees(np.arccos(np.clip(np.dot(-up,dd),-1,1)))
    TL,TR,BL,BR=inter(L,T),inter(R,T),inter(L,B),inter(R,B)
    ray=lambda p:np.array([p[0]-c[0],p[1]-c[1],f])
    # pose by scaling: hinge line TL-TR of length Wreal along X
    A=np.array([[TL[0],TL[1]],[TR[0],TR[1]],[BR[0],BR[1]],[BL[0],BL[1]]])
    # homography from (0,0),(1,0),(1,-1),(0,-1)
    P=np.array([[0,0],[1,0],[1,-1],[0,-1]],float); M=[]
    for (X,Y),(u,v) in zip(P,A-c):
        M.append([X,Y,1,0,0,0,-u*X,-u*Y,-u]); M.append([0,0,0,X,Y,1,-v*X,-v*Y,-v])
    H=np.linalg.svd(np.array(M))[2][-1].reshape(3,3)
    K=np.diag([f,f,1.]); G=np.linalg.inv(K)@H
    if G[2,2]<0: G=-G
    a,b=np.linalg.norm(G[:,0]),np.linalg.norm(G[:,1])
    s=Wreal/a                       # metres per unit
    ex=G[:,0]/a; ey=G[:,1]/b; ey=ey-ex*np.dot(ex,ey); ey/=np.linalg.norm(ey); ez=np.cross(ex,ey)
    t=G[:,2]*s; Hh=b*s
    if show: print("f=%.0f  phi(VP)=%.1f  H/W=%.3f  H=%.3f m  dist=%.2f m"%(f,phi,b/a,Hh,np.linalg.norm(t)))
    return dict(f=f,phi=phi,ratio=b/a,H=Hh,ex=ex,ey=ey,ez=ez,t=t,ray=ray)
def onplaneX(S,p,X):
    r=S['ray'](p); # point = lam*r ; (point-t).ex = X
    lam=(X+np.dot(S['t'],S['ex']))/np.dot(r,S['ex']); q=lam*r-S['t']
    return np.dot(q,S['ex']),np.dot(q,S['ey']),np.dot(q,S['ez'])
def onDoor(S,p,phi):
    # door plane: contains hinge (ex) and direction d=-cos(phi)*ey + sin(phi)*ezout
    out=S['ez'] if np.dot(S['ez'],S['t'])<0 else -S['ez']      # towards the camera
    d=-np.cos(np.radians(phi))*S['ey']+np.sin(np.radians(phi))*out; n=np.cross(S['ex'],d)
    r=S['ray'](p); lam=np.dot(S['t'],n)/np.dot(r,n); q=lam*r-S['t']
    return np.dot(q,S['ex']),np.dot(q,d)
if __name__=="__main__":
    S=solve(show=True)
    for f in (900,1000,1100,1200): solve(f=f,show=True)
    rng=np.random.default_rng(1); r=[solve(j=1.0,rng=rng) for _ in range(3000)]
    ph=np.array([q['phi'] for q in r]); ra=np.array([q['ratio'] for q in r]); ff=np.array([q['f'] for q in r])
    print("reading noise 0.6 px: phi %.1f +- %.1f | H/W %.3f +- %.3f | f %.0f +- %.0f"%(np.median(ph),ph.std(),np.median(ra),ra.std(),np.median(ff),ff.std()))
    out=S['ez'] if np.dot(S['ez'],S['t'])<0 else -S['ez']; sg=1 if np.dot(out,S['ez'])>0 else -1
    for name,p in (("latch front",(865.5,11.9)),("latch rear",(1037,7.75)),("label",(978,164)),("strut top",(875,166)),("bracket",(882,168)),("hinge end L",(867,190)),("hinge end R",(990,187.5))):
        for phi in (115,S['phi'],135):
            x,s=onDoor(S,p,phi); print("%-12s phi=%.0f  x=%.3f m from front edge, %.3f m from hinge"%(name,phi,x,s))
    for X in (0.0,0.02,0.04,0.06):
        x,y,z=onplaneX(S,(849,274),X); print("strut low end, if X=%.2f: y=%.3f below hinge, z=%.3f outboard"%(X,-y,z*sg))
    for X in (0.04,0.06,0.08,0.10):
        x,y,z=onplaneX(S,(875,166),X); print("strut top end, if X=%.2f: y=%.3f above hinge, z=%.3f outboard"%(X,y,z*sg))
