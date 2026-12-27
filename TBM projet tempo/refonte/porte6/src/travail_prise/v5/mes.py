# mesures rapides sans construire : volume, saillie, longueurs, bouts
import sys; import numpy as np, pieces6_prise as PR
for a,b in (eval(sys.argv[1]) if len(sys.argv)>1 else {}).items(): assert hasattr(PR,a),a; setattr(PR,a,b)
for k in (0,1):
    n=PR.NAPPE[k]
    if n: F=list(PR.FONDU); F[3*k]=PR.XC+n[0]+(8 if k else -8); PR.FONDU=tuple(F)
X=np.arange(PR.FONDU[0],PR.FONDU[3],1.); vol,ep=PR.volume(PR.surface,np.linspace(PR.FONDU[0],PR.FONDU[3],95),np.linspace(0,4,241)); e=PR._saillie(X); m=e.max(); f=e/m
print("volume %.1f cm3 saillie %.2f long 5%% %d mi-h %d | bas "%(vol,m,(f>.05).sum(),(f>.5).sum())+" ".join("%.0f:%.1f"%(x-PR.XC,z) for x,z in zip(X[::6],e[::6]) if x<PR.XC-40)+" | haut "+" ".join("%.0f:%.1f"%(x-PR.XC,z) for x,z in zip(X[::8],e[::8]) if x>PR.XC+40),flush=True)
