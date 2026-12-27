exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/t10.py",encoding="utf-8").read().split("S,Sn=sample")[0])
exec("def s_"+"x(): pass")
src=open(D+"t10.py",encoding="utf-8").read()
exec(src[src.index("V0=Pg[Tg[:,0]]"):src.index("s=np.array([signed")])
for nom in ("PP_ETIQUETTE_PRISE","ETIQUETTE_PP_LIMITES_H","ETIQUETTE_PP_PULL_TURN"):
    e=a[nom];Pe,Te=tris_of(e); S,Sn=sample(Pe,Te,4); Sn_=Sn
    out=[]
    for gn in ("PP_GARNITURE_HAUT","PP_GARNITURE_BAS"):
        Pg,Tg=tris_of(a[gn]);V0=Pg[Tg[:,0]];E1=Pg[Tg[:,1]]-V0;E2=Pg[Tg[:,2]]-V0
        out.append(np.array([signed(p,d) for p,d in zip(S,Sn)]))
    s=np.where(np.isnan(out[0]),out[1],np.where(np.isnan(out[1]),out[0],np.where(np.abs(out[0])<np.abs(out[1]),out[0],out[1])))
    print(nom,"hauteur min %.3f med %.3f max %.3f"%(np.nanmin(s),np.nanmedian(s),np.nanmax(s)))
