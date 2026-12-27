# compare_fact.py A B... : facteurs d'ensemble LISSES (ce qui est multiplie dans COMP), ecart a A sur les pixels couverts
import sys, numpy as np; sys.path.insert(0,"cockpit_d/socle"); import ensemble as EN
D=sys.argv[1:]
for z in ("coque","planche_centre","planche_cotes","console","volants","plafond","sieges"):
    F=[]
    for d in D: EN.SORT=d; F.append(EN.facteur(z,1024)); 
    a=np.load(D[0]+"/"+z+".npy"); m=a[::a.shape[0]//1024,::a.shape[0]//1024]>0
    print("%-15s"%z+" | ".join("moyenne %.2f, plus clair de 0,10 sur %4.1f %%, plus sombre sur %4.1f %%"%(f[m].mean(),100*((f-F[0])[m]>.1).mean(),100*((f-F[0])[m]<-.1).mean()) for f in F),flush=True)
