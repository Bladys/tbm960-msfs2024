exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
import mouvement_fus as K2
P.trous_(); F=np.load("por.npy"); ss=np.arange(90,125,.1); cc=au(ss)[0]
for t in np.arange(.205,.30,.005):
    G=np.linalg.inv(K2.etat(pilote=float(t))["PORTE_PILOTE"]); X=F@G[:3,:3].T+G[:3,3]; X=X[((X>[15,3.5,-147])&(X<[27,29,-112])).all(1)]
    if len(X)<2: continue
    f=f_haut(X,1); j=f.argmin(); r=REL(X[j:j+1])[:,0]; k=f<0; print("%.3f mini %.3f en %s s %.1f e %.2f d %.2f ; %d points dedans %s"%(t,f[j],X[j].round(2),ss[((r[:2]-cc)**2).sum(1).argmin()],r[3],r[2],k.sum(),"%s %s"%(X[k].min(0).round(2),X[k].max(0).round(2)) if k.any() else ""))
