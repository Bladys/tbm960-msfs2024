import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/outils"); sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/src")
from coupe import *
import cotes_train as K
L=charge(W+"t/train_c.npz"); N=charge(W+"t/nez.npz"); m=K.etat(0,None,0,0); print("ventre :",[n for n in N if "VENTRE" in n or "VIROLE" in n])
def bas(c,t,x):
    S=coupe(c,t,0,x)
    def f(a):
        if not len(S): return np.nan
        p,q=S[:,0,2],S[:,1,2]; k=((p-a)*(q-a)<=0)&(abs(p-q)>1e-9); w=(a-p[k])/(q[k]-p[k]); y=S[k,0,1]+w*(S[k,1,1]-S[k,0,1]); return round(y.min(),3) if len(y) else np.nan
    return f
for n,xs in (("TRAPPE_PORTE_G",(.3,3.0,5.0)),("TRAPPE_PORTE_D",(-.3,-3.0,-5.0))):
    c,t,o=L[n][:3]; M=m[o]; c=c@M[:3,:3].T+M[:3,3]
    for x in xs:
        g=bas(c,t,x); print(n,"x",x); 
        for a in (-44.6,-44.9,-45.2,-45.6,-46.5,-48,-78,-80,-82,-84,-85.5,-86.5,-87,-87.25,-87.6,-88,-90,-93):
            print("   a %.2f porte %s  capot %s ventre %s virole %s y_ventre %.3f"%(a,g(a),bas(*N["CAPOT_INF"][:2],x)(a),bas(*N["VENTRE_ARRIERE"][:2],x)(a),bas(*N["VIROLE_AR"][:2],x)(a),K.y_ventre(a)))
        if abs(x)<1: break
