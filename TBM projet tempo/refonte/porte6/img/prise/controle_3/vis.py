exec(open("ras.py").read())
exec(open("com.py").read())
vit=K.C("vitre_porte"); po=K.C("porte_pilote"); c,ea,eb,n=np.load("axes.npy")
lc=vit.proche(K.vers_carte(c[None])[0])[0][0]
q0=vit.a([lc])[0]; P0=vit.p([lc])[0]; lp,dp=po.proche(q0[None]); P1=po.p([lp[0]])[0]
print("largeur du montant vitre_porte -> porte_pilote au droit du creux : %.0f mm"%(np.linalg.norm(P1-P0)*25.4))
O=K.ebrasement("vitre_porte",12.0,bord_mm=9.0,rangs=24,pas_mm=10,tendre=False)
S0=[dict(x) for x in scene(0.0,decor=False)]
def ordinaire(S):
    S2=[]
    for o in S:
        if o["nom"]=="PP_GARNITURE_HAUT":
            keep=np.ones(len(o["t"]),bool); keep[ic]=False; keep[ie]=False
            S2.append(dict(o,t=o["t"][keep],n=o["n"][keep],col=o["col"][keep]))
        else: S2.append(o)
    return S2
def Oobj(ouv):
    V=O.V; N=O.N
    if ouv: A=np.array(K.AXES["PORTE_PILOTE"][0]); V=K.ouvre(V,ouv); N=K.ouvre(N+A,ouv)-A
    t=O.triangles(); return dict(nom="ORD",v=V,t=t,n=N[t],col=np.tile(COL["z_sable"],(len(t),1)),uv=None,tex=False)
def mesure(nom,oeil,ouv,f,taille=(1600,1200)):
    S=scene(ouv,decor=False); S2=ordinaire(S)+[Oobj(ouv)]
    cib=K.ouvre(P0[None],ouv)[0] if ouv else P0
    _,i1,z1=rend(S,oeil,cib,f=f,taille=taille,ids=True,ss=1); _,i2,z2=rend(S2,oeil,cib,f=f,taille=taille,ids=True,ss=1)
    W,H=taille; fw=unit(cib-oeil); rt=unit(np.cross(fw,(0,1,0))); up=np.cross(rt,fw)
    def pr(P):
        if ouv: P=K.ouvre(P,ouv)
        x=(P-oeil)@np.stack([rt,up,fw]).T; return np.stack([W/2+f*W*x[:,0]/x[:,2], H/2-f*W*x[:,1]/x[:,2]],1)
    E=pr(vit.p(np.arange(lc-60,lc+61,10.0))); d=E[-1]-E[0]; d/=np.linalg.norm(d); perp=np.array((-d[1],d[0]))
    w=pr(np.stack([P0,P1])); 
    if (w[1]-w[0])@perp>0: perp=-perp          # perp : vers la vitre
    larg=abs((w[1]-w[0])@perp)
    g1=[i for i,o in enumerate(S) if o["nom"]=="PP_GARNITURE_HAUT"][0]; g2=[i for i,o in enumerate(S2) if o["nom"] in ("PP_GARNITURE_HAUT","ORD")]; new=(i1==g1)&~np.isin(i2,g2)
    yy,xx=np.nonzero(new); Q=np.stack([xx+.5,yy+.5],1)-E[len(E)//2]; u=Q@d; v=Q@perp; half=np.linalg.norm(E[-1]-E[0])/2
    m=(np.abs(u)<half*1.6)&(np.abs(v)<larg*1.2)
    if m.sum()==0: print(f"{nom:28s} rien d'ajoute sur la vitre ; montant {larg:.0f} px"); return
    bins=np.round(u[m]/3).astype(int); wid=np.array([ (bins==b).sum()/3 for b in np.unique(bins)])
    print(f"{nom:28s} montant {larg:5.0f} px ; bossage qui depasse sur la vitre : maxi {np.percentile(wid,98):5.1f} px = {100*np.percentile(wid,98)/larg:4.1f} % ; longueur visible (>half) {(wid>wid.max()/2).sum()*3/half/2*120:.0f} mm env.")
mesure("oeil pilote, fermee",OEIL,0.0,2.2)
mesure("oeil pilote, 30 %",OEIL,0.3,2.2)
mesure("oeil pilote, 55 %",OEIL,0.55,2.2)
A=np.array(K.AXES["PORTE_PILOTE"][0]); ni=K.ouvre(np.array([[-1.,0,0]])+A,1.0)[0]-A; cr=K.ouvre(c[None],1.0)[0]
mesure("porte 100 % vue photo",cr+unit(ni+np.array((0,.05,-.35)))*30,1.0,1.6)
mesure("porte 100 % face",cr+ni*30,1.0,1.6)
mesure("porte 100 % photo dessous",cr+unit(ni+np.array((0,-.3,-.35)))*30,1.0,1.6)
mesure("porte 100 % oeil pilote",OEIL,1.0,2.2)
mesure("fermee, dos au siege face",c+K.normale(K.vers_carte(c[None])[0])[0]*30,0.0,1.6)
