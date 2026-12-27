exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/ctl/commun.py").read())
H=pickle.load(open(C+"haut.pkl","rb")); V,F=H["P"],H["F"]; out={}
for x in np.arange(290,541,2.0):
    S,_=coupe(V,F,x,(-55,0,-10,8)); P=S.reshape(-1,2); P=P[(P[:,0]<-.5)&(P[:,0]>-50)&(np.abs(P[:,1])<8)]
    k=np.polyfit(P[:,0],P[:,1],2); res=np.abs(np.polyval(k,P[:,0])-P[:,1]).max()
    S2,_=coupe(V,F,x,(-3,6,-4,6)); Q=S2.reshape(-1,2); zz=Q[(Q[:,0]>-1)&(Q[:,0]<.5)]; out[x]=(res,np.polyval(k,0),np.polyval(k,-25))
a=np.array([[x,*v] for x,v in out.items()]); g=(a[:,0]>=326)&(a[:,0]<=490)
print("face cabine (w -50..0) : ecart max a une courbe lisse en travers : dans la zone de la prise %.3f mm, hors zone %.3f mm"%(a[g,1].max(),a[~g,1].max()))
for j,n in ((2,"bord (w=0)"),(3,"w=-25")):
    d2=np.abs(np.diff(a[:,j],2)); print("le long du montant, %s : variation seconde max (pas 2 mm) zone prise %.3f mm, hors zone %.3f mm"%(n,d2[g[1:-1]].max(),d2[~g[1:-1]].max()))
print("x et ecart (mm) les plus forts :", [(int(x), round(float(r),2)) for x,r,*_ in a[np.argsort(-a[:,1])[:8]]]); print("zone prise, x les plus forts :", [(int(x), round(float(r),3)) for x,r,*_ in a[g][np.argsort(-a[g,1])[:4]]])
