import sys; sys.argv=["x","2.0"]
s=open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src/jeux_libres.py",encoding="utf8").read(); i=s.index("R_ = {}\nfor k in (1, -1):"); exec(s[:i]); t0=time.time()
for k,cible in ((1,("GAU_033","GAU_029","COCKPIT_PLANCHE_COTES")),(-1,("DRO_006","COCKPIT_PLANCHE_COTES"))):
    m=np.array([k,1,1.]); O=H0*m; Y=X*m-O; Y=Y[(Y[:,2]>12)]
    for c in cible:
        v,f=voisins[c]; A=v[f]; A=A[np.linalg.norm(A.mean(1)-O-AXE*120,axis=1)<170]; q=seme(A,1.5,g); T_=cKDTree(q); print(k,c,len(q),len(Y),flush=True)
        for d in (28,40,46,50,56): print("   avance",d," ".join("%5.1f"%min(T_.query(Y@rot(AXE,r).T+O+AXE*d,distance_upper_bound=25)[0].min(),99) for r in (-75,-60,-45,-30,0,30,45,60,75)),"%.0fs"%(time.time()-t0),flush=True)
