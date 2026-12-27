import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"); sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier")
import numpy as np, mouv_fus_escalier as K
from rampe3 import inter, R
n=np.array([-(K.R_I-K.R_S)[1],(K.R_I-K.R_S)[0]]); n/=np.hypot(*n); n=n if n[1]<0 else -n; k1=K.R_K+.22*n
L1=np.hypot(*(k1-K.R_S)); L2=2.68; L3=np.hypot(*(K.R_I-k1))-L2; a0=np.degrees(np.arctan2(*(K.R_BOUT-K.R_RAC)[::-1])); wrap=lambda a:(a+180)%360-180
print("L",L1,L2,L3)
th1=wrap(np.degrees(np.arctan2(*(k1-K.R_S)[::-1]))-a0)
for c in (1,.98,.95,.9,.8,.7,.6,.5,.45,.4,.35,.3,.25,.2):
    S=K._tour2(K.R_S,K.R_P,-K.ANGLE_R*(1-c)); k,h=inter(S,L1,K.R_I,L2+L3,-1); print("c%.2f D %.2f h2 %.2f K(%.2f;%.2f) th %.1f"%(c,np.hypot(*(S-K.R_I)),h,*k,wrap(np.degrees(np.arctan2(*(k-S)[::-1]))-a0+K.ANGLE_R*(1-c))))
print("th1",th1)
C=np.array([0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.]); T=np.array([-153.5,-159,-162,-161.5,-158.5,-153.5,-147,-139.5,-131,-120.5,th1])
def pchip(x,X,Y):
    h=np.diff(X); d=np.diff(Y)/h; m=np.zeros(len(X)); m[1:-1]=np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12),0); m[0],m[-1]=d[0],d[-1]; i=int(np.clip(np.searchsorted(X,x)-1,0,len(h)-1)); t=(x-X[i])/h[i]
    return Y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+Y[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
for c in np.linspace(0,1,21):
    S=K._tour2(K.R_S,K.R_P,-K.ANGLE_R*(1-c)); a=pchip(c,C,T); t=np.radians(a+a0-K.ANGLE_R*(1-c)); k=S+L1*np.array([np.cos(t),np.sin(t)]); o=[]
    for s in (1,-1): q,h=inter(k,L2,K.R_I,L3,s); d1=q-k; d2=K.R_I-q; o.append("(%.2f;%.2f) %.0f"%(*q,np.degrees(np.arctan2(d1[0]*d2[1]-d1[1]*d2[0],d1@d2))))
    print("c%.2f th %.1f S(%.2f;%.2f) K(%.2f;%.2f) KI %.3f/%.3f"%(c,a,*S,*k,np.hypot(*(k-K.R_I)),L2+L3),o)
