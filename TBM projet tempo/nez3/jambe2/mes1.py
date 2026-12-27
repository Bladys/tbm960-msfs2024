import sys,json,math
sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; J=W+"/nez3/jambe2/"
sys.path.insert(0,J+"src")
import types
import numpy as np, cotes_train as K
C=json.load(open(J+"cameras.json")); V=json.load(open(J+"vues.json"))
def pj(ph,X):
    c=C[ph]; Y=np.array(c["R"])@np.array(X,float)+np.array(c["t"]); return np.array([c["c"][0]+c["f"]*Y[0]/Y[2],c["c"][1]+c["f"]*Y[1]/Y[2],Y[2]])
def T(*p): return np.array(K.t(*p))
print("BRAS",K.BRAS_GALET_T,"COMPAS",K.COMPAS_HAUT_T,K.COMPAS_BAS_T,"GALET",K.GALET_T,"ALES",K.ALESAGE_JUPE,"Y_JUPE",K.Y_JUPE)
for ph in ("nd","n330kt","n960dh"):
    c=C[ph]; R=np.array(c["R"]); pos=-R.T@np.array(c["t"]); print(ph,"camera",np.round(pos,1))
    for n,p in dict(boulon_bas=(1.0,16.45,-2.55),boulon_haut=(1.0,17.95,-2.55),valve=(-.03,15.55,-2.85),coin_bras=(.66,15.88,-2.44),bord_bas=(.66,16.43,-2.16),bord_haut=(.66,17.93,-2.14),paroi=(.42,15.55,-2.54),index_haut_g=(.315,15.17,2.75),index_bas_g=(.315,14.27,2.75),butee_h=(1.9,15.13,2.6)).items():
        q=pj(ph,T(*p)); print("   %-14s %s  px/in %.1f"%(n,np.round(q[:2],1),c["f"]/q[2]))
    a=pj(ph,T(-.03,15.55,-2.9)); 
    for d in ((0,-1,0),(0,-.985,-.17),(0,-.968,-.25),(0,-.62,-.40)):
        d=np.array(d)/np.linalg.norm(d); b=pj(ph,T(*(np.array((-.03,15.55,-2.9))+.3*d))); print("   dir",np.round(d,2),"image",np.round((b-a)[:2],1),"angle depuis la verticale %.1f"%math.degrees(math.atan2((b-a)[0],(b-a)[1])))
