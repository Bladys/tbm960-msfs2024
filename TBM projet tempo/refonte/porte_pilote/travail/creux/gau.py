exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
import mouvement_fus as K2
P.trous_()
for nom in ("gau","por"):
    F=np.load(nom+".npy")
    for t in (0,.18,.20,.22,.24,.26,.28,.30,.33):
        G=np.linalg.inv(K2.etat(pilote=float(t))["PORTE_PILOTE"]); X=F@G[:3,:3].T+G[:3,3]; X=X[((X>[14,-11,-147])&(X<[27,29,-112])).all(1)]
        for fn,f in (("haut",lambda Q:f_haut(Q,1)),("bas",P.f_bas),("acc",P.f_acc)):
            v=f(X); j=v.argmin(); k=v<0; print("M",nom,"%.2f"%t,fn,"%.3f"%v[j],X[j].round(2),k.sum(),"%s %s"%(X[k].min(0).round(2),X[k].max(0).round(2)) if k.any() else "")
