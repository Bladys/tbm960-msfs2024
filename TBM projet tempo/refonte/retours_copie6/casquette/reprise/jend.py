import sys,numpy as np; sys.argv=["x"]; import maille as M
z=np.load("reprise/mod_porte_pilote.npz"); f=np.load("reprise/fus1.npz")
def mur(c,noms):
    k="GD"[c<0]; T=np.concatenate([(z if n in z.files else f)[n].astype(float) for n in noms(k)])*[c,1,1]; T=T[:,::-1] if c<0 else T
    g=(T[:,:,0].max(1)>19.5)&(T[:,:,1].min(1)<21)&(T[:,:,1].max(1)>10.8)&(T[:,:,2].min(1)<-110.5)&(T[:,:,2].max(1)>-122); T=T[g]; n=M.unit(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])); print("normales x",np.percentile(n[:,0],[5,50,95]).round(2)); return T[n[:,0]<.25]
for c in (1,-1):
    for nom,no in (("montant+pare-brise",lambda k:["PP6_MONTANT_"+k,"PP6_PARE_BRISE_"+k]),("+cadre int",lambda k:["PP6_MONTANT_"+k,"PP6_PARE_BRISE_"+k,"VITRE_PB_CADRE_INT"])):
        W=mur(c,no); t=np.arange(20,96.1,2.); j=np.arange(14,56.01,.25); Q=M.base(np.repeat(t,len(j)),np.tile(j,len(t))); D=M.signee(Q,W)[0].reshape(len(t),-1); print(c,nom,len(W))
        for i,a in enumerate(t):
            r=[]
            for d0 in (8,4.5,1.5,-1.4):
                k=np.flatnonzero(D[i]<d0); r.append(round(float(j[k[0]]),2) if len(k) else None)
            e=M.base(np.array([a]),np.array([56.]))[0]; print("  t%.0f"%a,r,"fin d=%.1f"%D[i,-1],e.round(2)) if a%4==0 or a<56 else None
