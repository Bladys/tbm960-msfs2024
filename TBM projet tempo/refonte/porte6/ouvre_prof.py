import sys,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; Z=np.load(A[0]); num={int(i):q for q,i in enumerate(Z["num"])}; TT,PO=Z["TT"],Z["PO"]
F=[(k.split("|"),Z[k]) for k in Z.files if k.startswith("F|") and "OCCULT" not in k and "CAB:" in k]; F=[(k,x,BVHTree.FromPolygons(x.reshape(-1,3).tolist(),np.arange(len(x)*3).reshape(-1,3).tolist())) for k,x in F]
for it,t in enumerate(TT):
    if t<.25 and t>0: continue
    L=[]
    for k in Z.files:
        if not k.startswith("M|"): continue
        q=k.split("|"); W=PO[it,num[int(q[3].split("_")[0])]]; Y=np.unique((Z[k].reshape(-1,3)@W[:3,:3].T+W[:3,3]).round(4),axis=0)
        for kf,x,b in F:
            y=x.reshape(-1,3); g=((Y>y.min(0)-.01)&(Y<y.max(0)+.01)).all(1); n=0; pire=(0,None)
            for v in Y[g]:
                p,m,i,d=b.find_nearest(Vector(v),.06)
                if p is None: continue
                s=(Vector(v)-p).dot(m)
                if s<-.0015 and abs(s)>.9*d: n+=1; pire=min(pire,(s,tuple(v.round(3))),key=lambda z:z[0])
            if n: L.append("%s x %s : %d sommets, %.0f mm en %s"%(q[2],kf[2],n,-pire[0]*1000,tuple(float(c) for c in pire[1])))
    print("t %.2f"%t," ; ".join(L)[:700] or "rien")
