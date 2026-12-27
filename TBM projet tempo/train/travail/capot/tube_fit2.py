import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from tube_fit import *
import math
print("camera O",np.round(O,1),"f",ca.f)
def mk(th,wl=1.0,cote=None):
    def f(p):
        q=[p[0],p[1],math.radians(th),p[2],p[3],p[4],p[5]]; S,C,c=contours(q); g,d=(S[0],S[1]) if S[0][:,0].mean()<S[1][:,0].mean() else (S[1],S[0]); k=int(np.argmin(C[:,1])); pr=[(C[k,2]-cote)/.05] if cote else []
        return np.r_[dl(g,G),dl(d,D),dl(c,L)*wl,pr,p[5]/math.radians(25)]
    return f
for th in (20,25,30,35,40,45,50):
  for cote in (-46.5,-46.8,-47.1):
    b=None
    for ph0 in (-.1,.1):
        s=least_squares(mk(th,1,cote),[-10.3,-47.2,ph0,1.22,1.5,0],x_scale=[.2,.3,.1,.1,.3,.1])
        if b is None or s.cost<b.cost: b=s
    p=b.x; q=[p[0],p[1],math.radians(th),p[2],p[3],p[4],p[5]]; S,C,c=contours(q); k=int(np.argmin(C[:,1])); u=geo(q)[1]; p0=geo(q)[0]; n=np.array([0,1.,0]); n=n-(n@u)*u; n/=np.linalg.norm(n); E=[]
    for sg in(-1,1):
        m=p0+sg*q[4]*n; t=(float(yv(10.3,m[2]))-m[1])/u[1]; E.append(np.round(m+t*u,2))
    ar=C[int(np.argmax(C[:,1]))]
    print("angle %d bas a %.1f : cout %.1f x0 %.2f a0 %.2f lacet %.1f R %.2f coupe %.0f | bas %s saillie %.2f | bord avant a la peau %s arriere %s | haut de la coupe %s h %.2f"%(th,cote,b.cost,q[0],q[1],math.degrees(q[3]),q[4],math.degrees(q[6]),np.round(C[k],2),float(yv(abs(C[k,0]),C[k,2])-C[k,1]),E[0],E[1],np.round(ar,2),ar[1]-float(yv(abs(ar[0]),ar[2]))))
