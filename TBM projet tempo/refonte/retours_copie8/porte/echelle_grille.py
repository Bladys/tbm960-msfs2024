import sys; sys.argv=["x"]; src=open("refonte/retours_copie8/porte/releve.py",encoding="utf-8").read(); exec(src[:src.index("import peau as K")]); import peau as K, pieces6_porte as PP
d=np.load(D+"module_mp.npz"); P=d["P"].astype(float); O=d["O"]; no=d["noms"].astype(str); s=np.isin(O,[k for k,n in enumerate(no) if "MP_" in n]); T=P[s]; w=np.random.default_rng(0).dirichlet([1,1,1],12); X=np.concatenate([T.reshape(-1,3),np.einsum("kj,ijl->ikl",w,T).reshape(-1,3)]); X=X[(X[:,1]>-9.5)&(X[:,1]<1.5)]; X=X[::max(1,len(X)//40000)]; q,e=K.vers_carte(X)[:2]; e=np.ravel(e)
A=np.arange(-125,-117.5,.8); print("a     "+" ".join("%6.1f"%a for a in A))
for y in np.arange(1.2,-9.5,-.8): print("y%5.1f"%y," ".join("%6.0f"%e[k].min() if (k:=(np.abs(X[:,1]-y)<.4)&(np.abs(X[:,2]-a)<.4)).any() else "     ." for a in A))
R_=K.C("porte_pilote")
for y in (9,7,5,4,3,2,1,0,-1,-2,-3,-4,-5,-6,-7,-8,-9): a=np.linspace(-146,-112,1400); g=-R_.proche(K.flanc(np.full(1400,float(y)),a,1))[1]; k=np.flatnonzero(g>0); print("y%d %s"%(y,"%.2f %.2f"%(a[k[0]],a[k[-1]]) if len(k) else "-"),end=" | ")
print(); A=np.arange(-142,-116,2.); print("S x a y=3",K.point(K.flanc(np.full(len(A),3.),A,1))[:,0].round(2)); print("XF",PP._pch(A,PP.XF).round(2)); print("creneau e niche -34")
