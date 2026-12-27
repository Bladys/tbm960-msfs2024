import numpy as np
D=np.load("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_jambe/travail/diag.npz")
f=D["champ"]; r,a,y=D["r"],np.degrees(D["a"]),D["y"]
print("epaisseur de paroi (nombre de cases de .02 ou f<0), lignes = angle, colonnes = y")
ys=[14.48,14.52,14.56,14.60,14.66,14.70,14.76,14.80,14.84,14.90,15.0]
print("angle "+" ".join("%6.2f"%t for t in ys))
for i in range(0,len(a),4):
    print("%5.0f "%a[i]+" ".join(("%d:%.2f"%(int((f[:,i,int(np.argmin(abs(y-t)))]<0).sum()), r[np.nonzero(f[:,i,int(np.argmin(abs(y-t)))]<0)[0].min()] if (f[:,i,int(np.argmin(abs(y-t)))]<0).any() else 9)).rjust(6) for t in ys))
v,F=D["CORPS_FUT_v"],D["CORPS_FUT_f"]; T=v[F]; C=T.mean(1); rc=np.hypot(C[:,0],C[:,2]); an=np.degrees(np.arctan2(C[:,0],C[:,2])); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(N,axis=1)/2; N/=np.maximum(2*A,1e-12)[:,None]
s=(C[:,1]<15.0)&(rc>2.05)&(rc<2.75)&(an>85)&(an<160)
for i in np.nonzero(s)[0][np.argsort(an[s])]:
    if A[i]>.004: print("an %4.0f r %.2f Y %.2f  n(r %.2f, Y %.2f) aire %.3f  sommets"%(an[i],rc[i],C[i,1],(N[i,0]*C[i,0]+N[i,2]*C[i,2])/rc[i],N[i,1],A[i]), np.round(T[i],2).tolist())
