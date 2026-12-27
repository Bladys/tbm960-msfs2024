import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"refonte/avion/src",T+"refonte/avion/src/fuselage"]
from mathutils.bvhtree import BVHTree; from mathutils import Vector; import mouv_fus_vitrage as Q
A=sys.argv[sys.argv.index("--")+1:]; Z=np.load(A[0]); mode=A[1]; num=list(Z["num"]); IN=.0254; S=np.diag([IN,IN,IN,1.]); Si=np.linalg.inv(S)
W0=S@Q.pose({},{"issue":0.})["ISSUE"]@Si; M=[(k.split("|"),Z[k]) for k in Z.files if k.startswith("M|") and k.split("|")[1].startswith(("ISSUE","VITRE_HUBLOT_R2"))]
arb=lambda t:BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(len(t)*3).reshape(-1,3).tolist())
F=[(k.split("|"),Z[k]) for k in Z.files if k.startswith("F|") and "OCCULT" not in k]
if mode=="haut": F=[(k,x[(x[...,1].max(1)>.55)]) for k,x in F]; F=[(k,x) for k,x in F if len(x)]
F=[(k,x,arb(x)) for k,x in F]
def essai(t,dx,dy,deb=None):
    if deb: Q.REPOSE["debut"]=deb
    PP=Q.pose({},{"issue":t}); P0=Q.pose({},{"issue":0.}); ou={}
    for k,X in M:
        g=k[1].replace("_MESH",""); g=g if g in PP else "ISSUE"; P=S@PP[g]@np.linalg.inv(P0[g])@Si; P[0,3]+=dx/1e3; P[1,3]+=dy/1e3
        Y=X.reshape(-1,3)@P[:3,:3].T+P[:3,3]
        if mode=="haut": Y3=Y.reshape(-1,3,3); Y3=Y3[Y3[...,1].max(1)>.6]
        else: Y3=Y.reshape(-1,3,3)
        if not len(Y3): continue
        b=None; lo,hi=Y3.min((0,1)),Y3.max((0,1))
        for kf,x,bf in F:
            y=x.reshape(-1,3)
            if (y.min(0)>hi).any() or (y.max(0)<lo).any(): continue
            b=b or arb(Y3); o=len(b.overlap(bf))
            if o: ou[k[1][6:17]+k[2][:16]+"x"+kf[1][:3]+kf[2][:22]]=o
    return ou
if mode=="haut":
    for dx,dy in [(0,0),(0,-2),(0,-4),(0,-6),(3,0),(3,-3),(5,-4)]:
        print("R dx %g dy %g"%(dx,dy),{t:sum(essai(t,dx,dy).values()) for t in (.30,.32,.34,.35,.36,.37,.38,.40,.42)},essai(.37,dx,dy))
elif mode=="bas":
    for deb in [float(v) for v in A[2:]]:
        R={t:essai(t,0,0,deb) for t in np.arange(.46,1.001,.03).round(2).tolist()}; print("R debut",deb,{t:v for t,v in R.items() if v} or "rien")
if mode=="table":
    import itertools
    Q.REPOSE["debut"]=.68
    Q.RETOUCHE=Q.RETOUCHE*0+np.c_[Q.RETOUCHE[:,0],Q.RETOUCHE[:,1:]*0]
    V={"g":[(.30,0,0),(.42,0,-1),(.46,4,0),(.50,8,4),(.54,14,14),(.58,20,26),(.60,22,30),(.62,22,32),(.66,14,24),(.70,4,10),(.76,0,0)],"h":[(.30,0,0),(.42,0,-1),(.46,4,0),(.50,8,4),(.54,20,14),(.58,30,28),(.60,32,32),(.62,30,34),(.66,16,26),(.70,4,10),(.76,0,0)],"i":[(.30,0,0),(.42,0,-1),(.46,4,0),(.50,4,4),(.54,8,14),(.58,12,28),(.60,14,32),(.62,14,34),(.66,8,26),(.70,2,10),(.76,0,0)],"d":[(.30,0,0),(.32,0,-5),(.35,0,-5),(.38,0,-3),(.42,0,-1),(.46,4,0),(.50,4,4),(.54,4,14),(.58,4,28),(.62,4,36),(.66,2,26),(.70,0,10),(.76,0,0)],"e":[(.30,0,0),(.32,0,-5),(.35,0,-5),(.38,0,-3),(.42,0,-1),(.46,8,0),(.50,12,4),(.54,16,14),(.58,20,26),(.62,20,30),(.66,12,20),(.70,4,8),(.76,0,0)],"f":[(.30,0,0),(.32,0,-5),(.35,0,-5),(.38,0,-3),(.42,0,-1),(.46,4,2),(.50,8,8),(.54,8,20),(.58,8,34),(.62,8,42),(.66,6,34),(.70,2,16),(.76,0,0)],
       "a":[(.30,0,0),(.32,0,-5),(.35,0,-5),(.38,0,-3),(.42,0,-1),(.46,8,0),(.50,8,0),(.54,4,4),(.58,0,14),(.62,0,16),(.66,0,8),(.70,0,0)],
       "b":[(.30,0,0),(.32,0,-6),(.35,0,-5),(.38,0,-3),(.42,3,0),(.46,14,0),(.50,14,0),(.54,8,6),(.58,4,18),(.62,2,22),(.66,0,12),(.72,0,0)],
       "c":[(.30,0,0),(.32,0,-8),(.35,0,-6),(.38,0,-3),(.42,6,0),(.46,18,0),(.50,16,2),(.54,14,8),(.58,12,14),(.62,10,16),(.66,5,10),(.72,0,0)]}
    v=np.array(V[A[2]],float); g=np.r_[np.arange(.28,.44,.01),np.arange(.44,.80,.015)].round(3); R={}
    for t in g[int(A[3])::1]:
        r=essai(float(t),np.interp(t,v[:,0],v[:,1]),np.interp(t,v[:,0],v[:,2])); r={k:n for k,n in r.items() if n}
        if r: R[float(t)]=r
    print("R",A[2],R or "rien")
