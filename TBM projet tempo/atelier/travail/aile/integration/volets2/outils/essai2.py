import sys, math; sys.dont_write_bytecode=True
W0="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W0+"commun",W0+"aile"]
import numpy as np, cotes_aile as G
np.set_printoptions(suppress=True,precision=1,linewidth=220)
g=dict(np=np,math=math,G=G); exec(open(sys.argv[1],encoding="utf8").read(),g)
for k in "ECI":
    P=g["coque"](k,"mobile"); dd,d0=g["stations"](k); print(k,"d0",round(d0,1),"dd",dd)
    n,m=P.shape[:2]; N=np.cross(P[1:,1:]-P[:-1,:-1],P[1:,:-1]-P[:-1,1:]); ar=np.linalg.norm(N,axis=2)/2; N/=np.maximum(2*ar[...,None],1e-9)
    c=(P[1:,1:]+P[:-1,:-1]+P[1:,:-1]+P[:-1,1:])/4; ax=np.array([g["ARETE"][k]]); 
    # sens : la normale doit s'eloigner du plan median, ou descendre
    z=N[n//2,m//2,1]; N*=-np.sign(z); bad=(N[...,2]*np.sign(np.arange(m-1)-(m//2)+.5)[None]<-.05)&(N[...,1]>.05)&(ar>.05)
    print("  facettes a contresens",[(int(i),int(j),N[i,j].round(2).tolist(),round(float(ar[i,j]),1)) for i,j in np.argwhere(bad)][:12])
    for i in (-1,-2,-4,-6): print("  station",i,"s",P[i,::4,0],"\n     h",P[i,::4,1],"\n     t",P[i,::4,2])
