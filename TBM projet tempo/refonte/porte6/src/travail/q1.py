import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; D=T+"refonte/porte6/src/travail/"; sys.path[:0]=[T+"refonte/avion/src/fuselage"]
import surface_fuselage as SF, tolerie as TO
def sa(x,y,a): x,y,a=map(np.atleast_1d,(x*1.,y*1.,a*1.)); th=np.arctan2(x,y-SF.YC(a)); return TO._long(th,a)-TO._long(np.zeros(len(a)),a)
# masques : pieces du siege
z=np.load(D+"modele_actuel.npz"); P=z["P"].astype(float)/.0254; M=z["M"]; nom=z["noms"]
for i,n in enumerate(nom):
    if "SIE" in n or "MASQ" in n.upper(): 
        V=P[M==i].reshape(-1,3); g=(V[:,1]>20)&(V[:,0]>0)
        if g.sum()>50 and V[g][:,1].max()>25: print(n,V[g].min(0).round(2),V[g].max(0).round(2))
# ou la casquette et la planche touchent la garniture : points noirs (CUIR de la coque) proches de D
q=np.load(D+"nuage.npz"); sad,m,nn,Q=q["sad"],q["M"],q["n"],q["Q"]
t=np.load(T+"refonte/porte6/src/peau_table.npz"); DD=t["D"]; s0,a0,h=float(t["s0"]),float(t["a0"]),float(t["h"])
i=np.clip(((sad[:,0]-s0)/h).round().astype(int),0,DD.shape[0]-1); j=np.clip(((sad[:,1]-a0)/h).round().astype(int),0,DD.shape[1]-1); e=-sad[:,2]-DD[i,j]
for c in (1,-1):
  for mot in ("COCKPIT_COQUE|CKP_COQUE__CUIR","PLANCHE_COTES|CKP_PLANCHE_B|","COCKPIT_COQUE|CKP_COQUE__GARN","COCKPIT_COQUE|CKP_COQUE"):
    g=np.array([mot in x or x.endswith(mot) for x in nom])[m]&(np.abs(e)<.25)&(sad[:,0]*c>0)&(sad[:,1]>-122)&(sad[:,0]*c>14); p=sad[g]
    print(c,mot,g.sum()," ".join("s%d:[%.1f..%.1f]"%(S,p[k,1].min(),p[k,1].max()) for S in range(14,64,3) for k in [np.abs(p[:,0]*c-S)<.6] if k.any()))
