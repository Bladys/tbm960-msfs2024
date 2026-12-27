# regress.py <avant.npz> <apres.npz> : non-regression, triangle par triangle (coordonnees arrondies a 0,002 in)
import sys, numpy as np
A=np.load(sys.argv[1]); B=np.load(sys.argv[2]); na=[n for n,g,o in A["noms"]]; nb=[n for n,g,o in B["noms"]]; g=dict((n,x) for n,x,o in B["noms"])
def cle(Z,n):
    v=Z["v_"+n].astype(float); t=Z["t_"+n]; c=np.sort(np.round(v[t]/.002).astype(np.int64)@np.array([1,100003,10000600009]),axis=1); m=v[t].mean(1); return c,v[t]
print("retires :",[n for n in na if n not in nb]); print("ajoutes :",[n for n in nb if n not in na]); same=[]; ch=[]
for n in nb:
    if n not in na: continue
    ca,ta=cle(A,n); cb,tb=cle(B,n); sa={tuple(c) for c in ca}; sb={tuple(c) for c in cb}; ra=np.array([tuple(c) not in sb for c in ca]); rb=np.array([tuple(c) not in sa for c in cb])
    if not ra.any() and not rb.any(): same.append(n); continue
    ch.append((n,g[n],int(ra.sum()),len(ca),int(rb.sum()),len(cb),ta[ra].reshape(-1,3) if ra.any() else None,tb[rb].reshape(-1,3) if rb.any() else None))
print(len(same),"objets identiques"); f=lambda q:"-" if q is None else "x %.1f/%.1f y %.1f/%.1f a %.1f/%.1f"%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max())
for n,gr,ra,la,rb,lb,qa,qb in ch: print("%-20s %-10s -%d/%d tri [%s]  +%d/%d tri [%s]"%(n,gr,ra,la,f(qa),rb,lb,f(qb)))
