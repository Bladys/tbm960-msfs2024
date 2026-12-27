import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"cockpit_d/zones/planche_centre/src/faux",T+"cockpit_d/zones/planche_centre/src",T+"cockpit_d/socle",T+"refonte/retours_copie6/console"]
import numpy as np, bandeau as BA, importlib
from bas_coque import h
I=BA.decale(BA.ouverture(0),-1.4)
def essai(S):
    pire={}
    for n in (-20,-60,-100,-140,-180,-200,-220,-235,-248,-254):
        C=S(I,-1.5-n); g=(C[:,1]>-12); m=[(float(h(u,n))-v,round(float(u)),round(float(v),1)) for u,v in C[g]]; m=[x for x in m if x[0]==x[0]]; pire[n]=tuple(np.round(min(m),1))
    return pire
def S(k,e,t):
    def f(I,d):
        C=np.array(I,float); v=C[:,1]; s=d/250; bas=np.clip(-v/16,0,1); C[:,1]=v+BA.PENTE_TAB*d*bas-np.maximum(v,0)*k*s**e; C[:,0]-=np.maximum(C[:,0]-300,0)*t*s; return C
    return f
for a in ((.14,1,0),(.3,2,.2),(.3,2,.25),(.35,2,.25),(.4,2,.22)): print(a,essai(S(*a)))
