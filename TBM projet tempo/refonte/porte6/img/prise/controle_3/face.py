exec(open("com.py").read())
vit=K.C("vitre_porte"); c,ea,eb,n=np.load("axes.npy")
lc=vit.proche(K.vers_carte(c[None])[0])[0][0]
tri=[]; noms=[]
for nm,o in R.items():
    if o["g"]!="PORTE_PILOTE": continue
    tri.append(o["v"][o["tv"]]); noms+= [nm]*len(o["tv"])
tri=np.concatenate(tri); noms=np.array(noms)
def ray(o,d,tr):
    a=tr[:,0]; e1=tr[:,1]-a; e2=tr[:,2]-a; h=np.cross(d,e2); det=(e1*h).sum(1); ok=np.abs(det)>1e-12; f=np.where(ok,1/np.where(ok,det,1),0); s=o-a; u=f*(s*h).sum(1); qq=np.cross(s,e1); v=f*(qq@d); t=f*(e2*qq).sum(1)
    g=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(t>0); 
    if not g.any(): return None,None
    i=np.flatnonzero(g)[t[g].argmin()]; return t[i],i
cen=tri.mean(1); tree=cKDTree(cen)
L_=np.arange(lc-160,lc+161,4.0); OFF=np.array([1,2,4,7,10,14,18,23,28,34,40.0])
E=np.full((len(L_),len(OFF)),np.nan); H=np.empty((len(L_),len(OFF)),object)
sens=None
for i,l in enumerate(L_):
    q=vit.a([l])[0]; nq=vit.normale([l])[0]
    for j,off in enumerate(OFF):
        qq=q[None]+nq[None]*off/MM   # carte : vers le dehors de la courbe (cote panneau)
        P=K.point(qq)[0]; N=K.normale(qq)[0]; o=P+N*2.0
        ix=np.array(tree.query_ball_point(P,1.6))
        if not len(ix): continue
        t,k=ray(o,-N,tri[ix])
        if t is not None: E[i,j]=(2.0-t)*MM; H[i,j]=noms[ix[k]]
np.set_printoptions(linewidth=220)
print("hauteur vue au-dessus de S (mm), colonnes = mm depuis le bord du montant vers l'exterieur :",OFF.astype(int).tolist())
for j,off in enumerate(OFF):
    col=E[:,j]; d2=np.abs(np.diff(col,2))
    print("  a %2d mm : min %.2f max %.2f ; plus grande variation de pente %.2f mm/(4mm)^2 ; trous %d ; pieces %s"%(off,np.nanmin(col),np.nanmax(col),np.nanmax(d2),np.isnan(col).sum(),sorted({str(h) for h in H[:,j] if h})))
