# compare_ens.py <dossier A> <dossier B>... : facteur d'ensemble pixel a pixel, sur les pixels eclaires de A (17 h 52)
import numpy as np, json, sys; from PIL import Image
D=sys.argv[1:]; Z=("coque","planche_centre","planche_cotes","console","volants","plafond","sieges"); n=1024
def lis(d,z): a=np.load(d+"/"+z+".npy").astype(np.float32); k=a.shape[0]//n; a=a.reshape(n,k,n,k); m=(a>0); return a.sum((1,3))/np.maximum(m.sum((1,3)),1),m.mean((1,3))
R=[np.mean([json.load(open(d+"/%s.json"%z,encoding="utf-8"))["quantiles"][2] for z in("planche_centre","planche_cotes")]) for d in D]; X={(d,z):lis(d,z) for d in D for z in Z}
vis=lambda d: np.mean([np.median(X[d,z][0][(X[D[0],z][1]>.9)&(X[D[0],z][0]>.004)]) for z in("planche_centre","planche_cotes")])
print("reference du json",np.round(R,4),"; mediane des planches sur les memes pixels",np.round([vis(d) for d in D],4))
for z in Z:
    m=(X[D[0],z][1]>.9)&(X[D[0],z][0]>.004); f=[np.clip((X[d,z][0][m]/r),0,1)**.75 for d,r in zip(D,R)]; f=[np.maximum(x,.16) for x in f]; print("%-15s"%z," | ".join("facteur median %.2f, ecart a A : median %+.2f, plus de 0,10 sur %.0f %%"%(np.median(x),np.median(x-f[0]),100*(np.abs(x-f[0])>.1).mean()) for x in f))
