import sys; sys.argv=["x"]; src=open("refonte/retours_copie8/porte/releve.py",encoding="utf-8").read(); exec(src[:src.index("import peau as K")]); import peau as K
d=np.load(D+"module_mp.npz"); P=d["P"].astype(float); T=d["T"]; O=d["O"]; no=d["noms"].astype(str); print(P.min(0).round(2),P.max(0).round(2))
N_=no
for k,n in enumerate(no):
    s_=O==k
    if not s_.any() or not ("MP_" in n or "SEUIL" in n): continue
    X=P[s_].reshape(-1,3); X=np.unique(X.round(2),axis=0); X=X[::max(1,len(X)//2500)]; q,e=K.vers_carte(X)[:2]; e=np.ravel(e); print(n,"y %.1f %.1f a %.2f %.2f e %.0f %.0f"%(X[:,1].min(),X[:,1].max(),X[:,2].min(),X[:,2].max(),e.min(),e.max()),"| y:a_min/a_max/e_max", " ".join("%d:%.1f/%.1f/%.0f"%(y,X[s,2].min(),X[s,2].max(),e[s].max()) for y in range(-9,3,2) for s in [np.abs(X[:,1]-y)<1] if s.sum()>3))
print(list(no)[:60])
