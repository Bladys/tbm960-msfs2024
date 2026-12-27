import sys,numpy as np; sys.argv=["x"]; import forme as Fo
m=np.load("reprise/mod_porte_pilote.npz"); f=np.load("reprise/fus1.npz"); Z=np.load("zone.npz")
P={k:m[k].astype(float) for k in m.files if k.startswith("PP")}; P.update({k:f[k].astype(float) for k in f.files if k.startswith("VITRE_PB")}); P.update({k:Z[k].astype(float) for k in Z.files if k.startswith("COC") and "CUIR" not in k and "COQUE" in k})
print([ (k,len(v)) for k,v in P.items() if not k.startswith("PP")])
for y in (17.6,18.,18.5,18.8,19.1):
    print("y",y); 
    for a in np.arange(-119.4,-113.9,.25):
        b=[]
        for k,T in P.items():
            g=(T[:,:,1].min(1)<=y)&(T[:,:,1].max(1)>=y)&(T[:,:,2].min(1)<=a)&(T[:,:,2].max(1)>=a)&(T[:,:,0].min(1)>18)
            if g.any():
                t=Fo.rayon(T[g],np.array([19.,y,a]),np.array([1.,0,0])); 
                if t is not None: b.append((round(19+t,2),k))
        print("  a%.2f"%a,sorted(b)[:3])
