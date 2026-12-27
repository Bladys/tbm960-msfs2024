exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/silhouette.py").read().split("xs=np.arange(270,571,4.0)")[0])
import pieces6_porte as Mo
Mo.vitre_poignee(); mo=K.ebrasement("vitre_porte6",12.0,bord_mm=9.0,rangs=11,pas_mm=24,tendre=False)
G["gele_pieces6_porte/ORD"]=dict(V=mo.V,T=mo.triangles()); A0=pts("ORD")
xs=np.arange(270,571,4.0); ed=[repere(x) for x in xs]; E0=np.array([e[0] for e in ed]); E1=np.array([e[0]-e[2]*68.6/IN for e in ed])
for nom,E in cams.items():
    F=u_(cen-E); r=u_(np.cross(F,[0,1.,0])); up=np.cross(r,F)
    pr=lambda P: np.stack([((P-E)@r)/((P-E)@F),((P-E)@up)/((P-E)@F)],1)
    e0=pr(E0); ax=u_(e0[-1]-e0[0]); nv=np.array([-ax[1],ax[0]]); w=pr((cen+Wd*.5)[None])[0]-pr(cen[None])[0]
    if nv@w<0: nv=-nv
    O=e0[0]; S=lambda q: ((q-O)@ax,(q-O)@nv); s0,n0=S(e0); s1,n1=S(pr(E1)); bins=np.linspace(s0[0],s0[-1],121); c=(bins[1:]+bins[:-1])/2; xx=np.interp(c,s0,xs); Zd=np.linalg.norm(cen-E)*IN
    def sil(P):
        s,n=S(pr(P)); idx=np.digitize(s,bins)-1; v=np.full(len(c),np.nan)
        for k in range(len(c)):
            g=idx==k
            if g.any(): v[k]=n[g].max()
        return v
    nu=sil(A0); av=sil(A); jo=sil(J); ex=av-nu; g=(xx>320)&(xx<500)&np.isfinite(ex); i=np.flatnonzero(g)[np.argmax(ex[g])]
    # au-dela de ce que le joint noir couvre deja
    exj=np.fmax(av,jo)-np.fmax(nu,jo); ij=np.flatnonzero(g)[np.nanargmax(exj[g])]
    larg=(np.fmax(nu,jo)-np.interp(c,s1,n1))
    print("%-12s saillie vue de la bosse (contre l'ebrasement sans bosse) %.1f mm ; au-dela du joint noir %.1f mm ; montant vu %.0f mm ; rapport %.0f %% puis %.0f %%"%(nom,ex[i]*Zd,max(exj[ij],0)*Zd,larg[ij]*Zd,100*ex[i]/larg[i],100*max(exj[ij],0)/larg[ij]))
