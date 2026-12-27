exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
P.trous_(); a=np.arange(-116.2,-115.4,.004)
for x in (22.40,22.45,22.50,22.60):
    print("x",x)
    for nom,m in (("tout",0),("sans trous",1)):
        l=[]
        for y in np.arange(13.1,14.2,.05):
            X=np.c_[np.full(len(a),x),np.full(len(a),y),a]; g=(f_haut(X,1) if m else f_haut(X))<0; l.append(a[np.nonzero(g)[0].max()] if g.any() else -999)
        print(nom," ".join("%.3f"%(v+115) for v in l))
z=np.load("haut_m.npz")["V"]
print(z[[1689,1690,1691,1692,354]].round(3)); X=z[[1689,1690,1691,1692,354]]; print("trous :",[[round(float(v),2) for v in g(X)] for g in P.TROUS_HAUT])
