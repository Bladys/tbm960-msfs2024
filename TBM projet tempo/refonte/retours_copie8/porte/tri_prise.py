# triangulation de la levre et du bord glace de la fente (F-HAHF + p14) : (s, h) pour chaque t ; h = hauteur vers le milieu de l'ouverture
src=open("refonte/retours_copie8/porte/mesure_prise3.py",encoding="utf-8").read(); exec(src[:src.index("al=np.linspace")]); from scipy.optimize import least_squares
from scipy.interpolate import RegularGridInterpolator as I_
X_=x[ix]; o_=np.argsort(X_); X_=X_[o_]; A=A[:,o_]; s=s[:,o_]; sg=np.linspace(0,1,40); Lm=s[-1]
G2=np.stack([[np.interp(sg*Lm[i],s[:,i],A[:,i,k]) for i in range(len(X_))] for k in range(3)],-1); f=I_((X_,sg),G2,bounds_error=False,fill_value=None); fl=lambda t:np.interp(441-t,X_,Lm)
def P_(t,s_): return f(np.array([[441-t,s_/fl(t)]]))[0]
def nrm(t,s_): a=P_(t+2,s_)-P_(t-2,s_); b=P_(t,s_+1)-P_(t,s_-1); n=np.cross(a,b); n/=np.linalg.norm(n); c=np.array([22.5,17,-133]); return n*np.sign((c-P_(t,s_))@n)
w1,w2=np.load(D+"calefh_0.npy"),np.load(D+"cale3_0.npy")
def pj(w,p): R=rot(w[:3]); c=R@(p-w[3:6]); return np.array([w[6]*c[0]/c[2]+w[7],w[6]*c[1]/c[2]+w[8]])
p14=lambda *L:np.array([(300+a/1.5,300+b/1.5) for a,b in L]); fh=lambda *L:np.array([(370+.23333*a,580+.23333*b) for a,b in L])
def ecart(w,p,L): q=pj(w,p); i=np.argsort(((L-q)**2).sum(1))[:2]; a,b=L[i[0]],L[i[1]]; d=(b-a)/np.linalg.norm(b-a); return (q[0]-a[0])*d[1]-(q[1]-a[1])*d[0]
for nom,F1,F2 in (("levre",fh((290,370),(320,450),(340,560),(355,640),(358,770)),p14((143,648),(158,700),(180,760),(205,815),(225,850))),("bord glace",fh((218,350),(235,450),(262,600),(290,745)),p14((120,645),(140,690),(165,745),(195,800),(215,840)))):
    for t in (15,30,45,60,75,90):
        r=least_squares(lambda v:[ecart(w1,P_(t,v[0])+nrm(t,v[0])*v[1]/25.4,F1),ecart(w2,P_(t,v[0])+nrm(t,v[0])*v[1]/25.4,F2)],[30.,5.]); print(nom,"t",t,"s %.1f h %.1f  reste %.2f"%(*r.x,r.cost**.5))
for t,s_ in ((0,0),(50,0),(50,30),(50,45),(100,0),(100,45)): print("nominal",t,s_,"p14",pj(w2,P_(t,s_)).round(0),"dans plis.jpg",((pj(w2,P_(t,s_))-300)*1.5).round(0),"fh plis",((pj(w1,P_(t,s_))-[230,160])*2+[906,0]).round(0))
