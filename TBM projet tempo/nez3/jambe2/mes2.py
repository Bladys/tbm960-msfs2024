import sys,json,math
sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; J=W+"/nez3/jambe2/"
sys.path.insert(0,J+"src")
import numpy as np, cotes_train as K
C=json.load(open(J+"cameras.json"))
def pj(ph,X):
    c=C[ph]; Y=np.array(c["R"])@np.array(X,float)+np.array(c["t"]); return np.array([c["c"][0]+c["f"]*Y[0]/Y[2],c["c"][1]+c["f"]*Y[1]/Y[2],Y[2]])
def T(*p): return np.array(K.t(*p))
c=C["nd"]; pos=-np.array(c["R"]).T@np.array(c["t"]); print("camera nd dans T",np.round((K.H2T@np.r_[pos,1])[:3],2))
for ph in ("n330kt","n960dh","fhahf"):
    c=C[ph]; pos=-np.array(c["R"]).T@np.array(c["t"]); print("camera",ph,"dans T",np.round((K.H2T@np.r_[pos,1])[:3],2))
def dn(q): return (np.array(q[:2])-np.array([430,40]))*1172/560/1.18
for Y in (14.5,14.75,15,15.4,15.75,16,16.5,17,17.5):
    print(Y,"boite arriere",np.round(dn(pj("nd",T(2.6,Y,-.66))),0),"boite avant",np.round(dn(pj("nd",T(2.56,Y,1.04))),0),"paroi z-1.4",np.round(dn(pj("nd",T(2.0,Y,-1.4))),0),"dos",np.round(dn(pj("nd",T(0,Y,-2.4))),0))
