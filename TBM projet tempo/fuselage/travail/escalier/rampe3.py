import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, mouv_fus_escalier as K
R=lambda t:np.array([[np.cos(np.radians(t)),-np.sin(np.radians(t))],[np.sin(np.radians(t)),np.cos(np.radians(t))]])
def inter(A,ra,B,rb,s):
    d=B-A; D=np.hypot(*d); x=(ra*ra+D*D-rb*rb)/(2*D); h2=ra*ra-x*x; u=d/D; return A+u*x+s*np.array([-u[1],u[0]])*np.sqrt(max(h2,0)),h2
def chaine(c,th0,th1,sag=.22,L2=2.68,forme=lambda c:c):
    n=np.array([-(K.R_I-K.R_S)[1],(K.R_I-K.R_S)[0]]); n/=np.hypot(*n); n=n if n[1]<0 else -n      # vers le bas
    k1=K.R_K+sag*n; L1=np.hypot(*(k1-K.R_S)); L3=np.hypot(*(K.R_I-k1))-L2; S=K._tour2(K.R_S,K.R_P,-K.ANGLE_R*(1-c)); t=(K.R_BOUT-K.R_RAC)/np.hypot(*(K.R_BOUT-K.R_RAC)); t=R(-K.ANGLE_R*(1-c))@t
    d1=(k1-K.R_S)/L1; a1=np.degrees(np.arctan2(*(k1-K.R_S)[::-1])-np.arctan2(*(K.R_BOUT-K.R_RAC)[::-1])); a1=(a1+180)%360-180
    a=th0+(a1-th0)*forme(c); k=S+L1*(R(a)@t); return S,k,L1,L2,L3,a,a1
if __name__=="__main__":
    for th0 in (-153.5,-157,-160,-163):
        print("th0",th0)
        for c in np.linspace(0,1,11):
            S,k,L1,L2,L3,a,a1=chaine(c,th0,None); D=np.hypot(*(k-K.R_I)); o=[]
            for s in (1,-1): q,h=inter(k,L2,K.R_I,L3,s); d1=(q-k); d2=K.R_I-q; o.append("K2(%.2f;%.2f) pli %.0f"%(*q,np.degrees(np.arctan2(d1[0]*d2[1]-d1[1]*d2[0],d1@d2))))
            print("  c%.1f S(%.2f;%.2f) K(%.2f;%.2f) KI %.2f/%.2f  th %.0f "%(c,*S,*k,D,L2+L3,a),o)
