exec(open("ras.py").read())
S=scene(); c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
_,idb,Z=rend(S,c+unit(n*.95-ea*.35)*12,c+ea*1.6,haut=ea,f=1.55,taille=(640,1100),etiq=ETIQ,ids=True,ss=1)
for p in ((410,850),(460,900),(520,770),(260,480)):
    k=idb[p[1],p[0]]; print(p,S[k]["nom"] if k>=0 else None, Z[p[1],p[0]].round(1))
