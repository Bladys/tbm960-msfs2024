exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
trous_()
# region de la prise : echantillons sur la surface f_haut
C0=np.array([19.5,21,-128.0])
g=np.stack(np.meshgrid(np.arange(16,24,.1),np.arange(16,27,.1),np.arange(-137,-120,.1),indexing="ij"),-1).reshape(-1,3)
r=REL(g); b=bosse_pm(g,r); k=np.abs(b)>.002; f=f_haut(g); s=k&(np.abs(f)<.06)
q,v=qv(g[s]); rr=r[:,s] if r.ndim==2 else None
print("points bosse",k.sum(),"pres de la surface",s.sum()); 
for nom,x in (("q",q),("v",v),("d",rr[2]),("w",rr[4]),("dl",rr[12]),("d-dl",rr[2]-rr[12]),("b",b[s]),("paroi",paroi(rr))): print(nom,np.percentile(x,[0,5,25,50,75,95,100]).round(3))
i=(np.abs(rr[2]-rr[12])<.07)&(np.abs(paroi(rr))<.3); print("sur la ligne d=dl :",i.sum(), "bosse la",np.percentile(b[s][i],[0,25,50,75,100]).round(3) if i.any() else "")
for d in np.arange(-3.3,-.9,.15):
    j=np.abs(rr[2]-d)<.06; jj=j&(np.abs(q-1.95)<.2); print("%.2f"%d, jj.sum(), "w %.3f paroi %.3f b %.3f"%(rr[4][jj].mean(),paroi(rr)[jj].mean(),b[s][jj].mean()) if jj.any() else "")
print(inspect.getsource(f_haut) if "inspect" in globals() else "")
