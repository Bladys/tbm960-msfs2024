import sys,pickle; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src/travail_porte/corr/neuf",T+"refonte/porte6/src"]; import numpy as np, peau as K, pieces6_porte as M
D={n:K.Maille(*v) for n,v in pickle.load(open(T+"refonte/porte6/src/travail_porte/corr/mailles.pkl","rb")).items()}
A=D["PP_GARNITURE_HAUT"]+D["PP_GARNITURE_BAS"]; B=D["PP6_MONTANT_G"]+D["PP6_PAROI_BASSE_G"]; c=K.C("porte_pilote")
R=K.controle_joint(A,B,"porte_pilote",10.0); j,m=R["jeu"],R["marche"]; P=K.point(R["q"]); nic=(P[:,2]>-125.9)&(P[:,1]<1.6); ok=np.isfinite(j)&~nic
print("jeu porte : %d points, hors marchepied %d mesures ; min %.2f med %.2f max %.2f ; hors 4+-0,5 : %d ; marche max %.2f"%(len(j),ok.sum(),j[ok].min(),np.median(j[ok]),j[ok].max(),(abs(j[ok]-4)>.5).sum(),np.nanmax(abs(m[ok])))); b=ok&(abs(j-4)>.5); print(" ecarts",np.c_[P[b],j[b]].round(2).tolist()[:8]); b=~np.isfinite(j)&~nic; print(" sans mesure hors marchepied",P[b].round(1).tolist()[:8]," longueur marchepied mm",nic.sum()*10)
J=D["PP6_JOINT_PORTE"]; q,e=K.vers_carte(J.V); l,d=c.proche(q); f=abs(d)<1.5; o=np.sort(l[f&(e>-3.5)]); print("levre : profondeur au milieu du jeu min/max",e[abs(d)<.7].min().round(2),e[abs(d)<.7].max().round(2),"plus grand trou le long mm",np.diff(np.r_[o,o[0]+c.longueur_mm]).max().round(1),"(marchepied)")
for nom,a,b,k in (("ceinture_g","PP_GARNITURE_HAUT","PP_GARNITURE_BAS",1),("ceinture_d","PP6_MONTANT_D","PP6_PAROI_BASSE_D",1)):
    for x,y in ((a,b),(b,a)):
        try: r=K.controle_joint(D[x],D[y],nom,10.); g=np.isfinite(r["jeu"]); print(nom,x[:16],"jeu",np.nanmin(r["jeu"]).round(2),np.nanmedian(r["jeu"]).round(2),np.nanmax(r["jeu"]).round(2),"marche",np.nanmax(abs(r["marche"])).round(2),g.sum(),"/",len(g))
        except Exception as x_: print(nom,repr(x_)[:100])
for n in ("PP_GARNITURE_HAUT","PP_GARNITURE_BAS","PP_ACCOUDOIR","PP_JOINT_GLACE","PP_PLACARD","PP_LISERE"):
    V=D[n].V; V=V[c.proche(K.vers_carte(V)[0])[1]>-45] if n not in("PP_ACCOUDOIR",) else V[::3]
    if not len(V): continue
    r,t=K.degagement(V,"PORTE_PILOTE",detail=True); g=np.isfinite(r); i=np.argmin(np.where(g,r,9e9)); print("degagement",n,round(float(r[i]),2),"mm au point",V[i].round(2).tolist(),"ouverture",t[i])
V=np.concatenate([D[n].V for n in ("PP_GARNITURE_HAUT","PP_GARNITURE_BAS","PP_LISERE","PP_ACCOUDOIR")]); q,e=K.vers_carte(V); V=V[(c.proche(q)[1]>-8)&(e>-14)]; Pj=K.point(c.a(c.stations(9))); pire=[]
for t in (0,.0005,.001,.0015,.002,.003,.004,.006,.009,.013,.02,.03,.05):
    X=K.ouvre(V,t); q,e=K.vers_carte(X); d=c.proche(q)[1]; g=(e<-2.9)&(e>-5.1)&(d>-4); w=K.point(q)[:,1:]; g&=~((w[:,1]>-125.7)&(w[:,1]<-117.3)&(w[:,0]<-6)); pire.append((t,float(d[g].max()) if g.any() else None))
print("bord de porte dans l'epaisseur de la levre : t le plus grand (levre a -1,7) :",[(t,None if x is None else round(x,2)) for t,x in pire])
R_,col,DE=pickle.load(open(T+"refonte/porte6/src/travail_porte/blend.pkl","rb")); BL={r[0]:r for r in R_}
for n in ("PP_LEVIER_INT","PP_BOUTON","PP_BOUCHE_AIR","PP_TIRETTE","PP_BAGUE_BOUTON","PP_COUTURES"):
    r,t=K.degagement(BL[n][2][::3],"PORTE_PILOTE",detail=True); g=np.isfinite(r); print("degagement",n,round(float(r[g].min()),1) if g.any() else "loin")
for x in DE:
    o,nn=np.array(x["o"]),np.array(x["n"]); r=BL[x["sur"]]; X=r[2][r[5]]; h=((X-o)@nn); ax=np.array(x["x"]); ay=np.cross(nn,ax); u,v=(X-o)@ax,(X-o)@ay; g=(abs(u.mean(1))<x["l"]/2)&(abs(v.mean(1))<x["h"]/2)&(abs(h.mean(1))<.6); print("decor",x["nom"],"ecart a la piece, po : ",h[g].min().round(3) if g.any() else None,h[g].max().round(3) if g.any() else None,g.sum())
