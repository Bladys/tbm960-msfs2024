import numpy as np,json,collections; Z=np.load("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/atelier_cabine/forme_cabine_parois.npz"); K=json.loads(str(Z["K"])); c=collections.Counter(); a=collections.Counter()
for i,n in zip(*np.unique(Z["I"],return_counts=True)): c[K[i]["noeud"]]+=int(n); a[K[i]["planche"]]+=int(n)
print(c); print(a); P=Z["P"]; print("NaN",np.isnan(P).sum(),np.isnan(Z["N"]).sum())
