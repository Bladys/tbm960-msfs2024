"""camera calee de F-HAHF (camHAHF.npy de mecavolet) : projection de points (s,h,t) des rails et retour photo -> (s,h) dans un plan t"""
import sys; sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0]=[W+"/commun",W+"/aile"]
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
c=np.load(W+"/travail/aile/mecavolet/camHAHF.npy"); p,O=c[:7],c[7:]
def H(k,P): return np.array([G.RAILS[k].pt(*q) for q in P])*25.4
def proj(X):
    az,el,ro,e,u,v,k=p; d=np.array([np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)]); r=np.array([np.sin(az),0,-np.cos(az)]); up=np.cross(d,r); up=up if up[1]>0 else -up
    Y=X-O; w=1/(1-(Y@d)*k*1e-6); x=(Y@r)*w; y=(Y@up)*w; co,s=np.cos(ro),np.sin(ro); return np.stack([u+e*(co*x-s*y),v-e*(s*x+co*y)],1)
def ramene(k,L,t): return np.array([least_squares(lambda q:(proj(H(k,[(q[0],q[1],t)]))-np.array(u)).ravel(),(0,250)).x for u in L])
def hp(k,s,t,face="b"):
    h=300.0; R=G.RAILS[k]
    for _ in range(14): P=R.pt(s,h,t); h+=(float((G.y_haut if face=="h" else G.y_bas)(float(P[0]),float(P[2])))-float(P[1]))/G.H_VOLET[1]*25.4
    return h
if __name__=="__main__":
    np.set_printoptions(suppress=True,precision=1,linewidth=200); print("az %.1f el %.1f ro %.2f ech %.3f"%(*np.degrees(p[:3]),p[3]))
    VE=22.0; lame=lambda s:16.5-1.1*min(s,200.0)/200.0-5.0*max(0.0,(s-200.0)/(285-200.0))**2
    print("bas du modele : s, joint (peau) px, bord de la plaque px, ecart px")
    for s in (0,30,60,100,150,200,250):
        h=hp("E",s,VE); a,b,d=proj(H("E",[(s,h,24.3),(s,h-lame(s),24.3),(s,h-lame(s)-2.5-3*np.clip((s-30)/200,0,1),22.3)])); print(s,a,b,d,(b-a)[1].round(1),(d-a)[1].round(1))
    f=lambda x,y,x0=1945,y0=1245,k=6.0:(x0+x/k,y0+y/k)
    print("photo, trait haut (plan t=24):",[tuple(q) for q in ramene("E",[f(985,107),f(1100,104),f(1250,98)],24.3).round(1)])
    print("photo, trait bas  (plan t=24):",[tuple(q) for q in ramene("E",[f(985,134),f(1100,134),f(1250,134),f(1330,134),f(1600,130),f(1720,121)],24.3).round(1)])
    print("peau du modele h a t=24 :",[(s,round(hp("E",s,24.3),1)) for s in (0,20,50,90,100,130,150,200,250)])
    g=lambda x,y:(1845+x/6.0,1295+(y-490)/6.0)
    print("C trait (plan t=50)",ramene("C",[g(130,625),g(400,625),g(800,617),g(900,611),g(1200,606),g(1500,601)],50.0).round(1).tolist()); print("peau C h t=50 :",[(s,round(hp("C",s,50),1)) for s in (-340,-250,-100,0,100,200,300)])
    print("C en t=46 vis bas",ramene("C",[g(940,635),g(1157,634),g(1538,626)],48.0).round(1).tolist())
    print("I trait (plan t=56)",ramene("I",[g(50,832),g(400,828),g(600,828),g(1100,836)],56.0).round(1).tolist()); print("peau I h t=56 :",[(s,round(hp("I",s,56),1)) for s in (-250,-150,-100,0,100,200,300)])
