"""avance d(q) et abaissement e(q) du nez : rendu officiel de dessus (contours droit et gauche, 5,8 px/in) + photo aerienne (contour bas)"""
import sys; exec(open(sys.argv[2]+"/top2.py",encoding="utf-8").read().split('if __name__')[0]); ct=np.array(json.load(open(sys.argv[2]+"/topcam.json")))
p=np.array(json.load(open(sys.argv[2]+"/air.json"))); cA=p[:7]; kA=p[7]; WA=(2560,1707)
def fl(X): X=np.asarray(X,float).reshape(-1,3); return X+np.stack([0*X[:,0],kA*(np.minimum(np.abs(X[:,0]),260)/250)**2,0*X[:,0]],1)
OA=np.array([(2221.5,1172),(2230,1173.8),(2240,1175.3),(2250,1177),(2260,1178),(2270,1178.5),(2280,1177),(2285,1175),(2290,1172.5),(2300,1167),(2310,1160),(2320,1153),(2330,1145),(2340,1136.5),(2350,1127),(2360,1115.5),(2368,1104),(2380,1088)])+[0,100.]
B0=S.BA; _qB,_=0,0
LQ=np.array([230.7,231.96,235.72,236.98,237.8,238.8,240.5,242,246,250,260]); LS=np.array([6.6,6.9,7.5,7.6,7.7,10,13,16,14,12,12])
def mk(ND,d,e):
    x=np.r_[ND[0]-1.5,ND,ND[-1]+3]; f=S.pchip(x,np.r_[0,d,0]); g=S.pchip(x,np.r_[0,e,0]); a,b=x[0],x[-1]
    F=lambda h,q: np.where((q>a)&(q<b),h(np.clip(q,a,b)),0.)
    def br(q,t):
        q,t=np.broadcast_arrays(np.asarray(q,float),np.asarray(t,float)); P0=S.brut(q,t); 
        try: S.BA=lambda q: B0(q)+F(f,np.asarray(q,float)); P1=S.brut(q,t)
        finally: S.BA=B0
        s=(B0(q)-P0[...,2])/np.interp(q,LQ,LS); P=P0+(P1-P0)*(1-S.lisse(s,.3,1.))[...,None]; P[...,1]-=F(g,q)*(1-S.lisse(s,.1,.95)); return P
    return br
qs=np.r_[np.arange(226,232,1.0),np.arange(232,258,.4),np.arange(258,266,2.)]; ts=np.r_[np.linspace(-1,-.62,12),np.linspace(-.6,.6,81),np.linspace(.62,1,12)]
def top_(P,sg,Yh,Xh):
    mir=M if sg>0 else 1.0; I=pj(ct,(P*mir).reshape(-1,3)).reshape(P.shape[:2]+(2,)); x=contourx(I,Yh,sg)
    y=[]
    for j in range(I.shape[1]): a,b=I[:,j,0],I[:,j,1]; o=np.argsort(a); y.append(np.interp(Xh,a[o],b[o],left=1e9,right=1e9))
    return x,np.min(y,0)
def air(P):
    I=proj(cA,fl(P),WA).reshape(P.shape[:2]+(2,)); Y=[]
    for j in range(I.shape[1]): a,b=I[:,j,0],I[:,j,1]; o=np.argsort(a); Y.append(np.interp(OA[:,0],a[o],b[o]))
    return np.max(Y,0)-OA[:,1]
YD=D[(D[:,0]>=956)&(D[:,0]<=1140)&((D[:,0]<1022)|(D[:,0]>1046))]; YG=Gc[(Gc[:,0]>=956)&(Gc[:,0]<=1024)|((Gc[:,0]>=1108)&(Gc[:,0]<=1140))]
def ec(br):
    P=br(qs[:,None],ts[None]); xd,yd=top_(P,1,YD[:,0],H[2:,0]); xg,_=top_(P,-1,YG[:,0],H[2:,0]); return xd-YD[:,1],yd-H[2:,1],xg-YG[:,1],air(P)
if __name__=="__main__":
    ND=np.array([234.,236,237.5,239,240,241,242,243,244,245,246,247.5,249,251,253.]); n=len(ND); z=np.zeros(n)
    for nom,br in (("commune",S.brut),):
        a,b,c,d=ec(br); print(nom,"droite x px",np.round(a,1)[::4],"haut",np.round(b,1)[::3],"gauche",np.round(c,1)[::3],"air",np.round(d,1))
    for libre in (0,1):
        def r(y): d=y[:n]; e=y[n:] if libre else z; a,b,c,f=ec(mk(ND,d,e)); return np.r_[a/1.0,b/.6,c/1.0,f/1.5,np.diff(np.r_[0,d,0],2)*.25,np.diff(np.r_[0,e,0],2)*1.5,e*.8]
        s=least_squares(r,np.r_[z+2,z] if libre else z+2.,max_nfev=60); d=s.x[:n]; e=s.x[n:] if libre else z; a,b,c,f=ec(mk(ND,d,e)); print("modele",libre,"cout %.1f"%s.cost); print(np.c_[ND,d,e,B0(ND)+d].T)
        print(" droite",np.round(a,1)[::3],"\n haut",np.round(b,1)[::2],"\n gauche",np.round(c,1)[::3],"\n air",np.round(f,1)); json.dump(dict(n=ND.tolist(),d=d.tolist(),e=e.tolist()),open(sys.argv[2]+"/nezb%d.json"%libre,"w"))
