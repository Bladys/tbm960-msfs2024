import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
src=open(sys.argv[2]+"/partie1_surface.py",encoding="utf-8").read(); exec(src[:src.index("# ==== FIN DE LA SURFACE")])
# 1. egalite a la limite
L=LIM; print("ecart max a la limite (in): %.4f"%np.abs(BOUT.point(L)-S.PEAU.point(L)).max())
a=np.degrees(np.arccos(np.clip((BOUT.normale(L)*S.PEAU.normale(L)).sum(1),-1,1))); print("angle des normales a la limite max %.2f deg"%a.max(), "en",L[a.argmax()])
# 2. silhouette de face
qs=np.linspace(225,QS,500); ts=np.linspace(-1,1,401)
def face(f):
    P=f(qs[:,None],ts[None]).reshape(-1,3); return P
for nom,f in (("commune",S.brut),("corrigee",brut)):
    P=face(f); r=[]
    for (y,h) in S.SILHOUETTE_EXT:
        X=y/.0254; Y=S.H_SOMMET+h/.0254; 
        # distance signee du point mesure au contour exterieur : on cherche le minimum de y (bas) ou le maximum de x a cette hauteur
        if h>-.45: m=np.abs(P[:,1]-Y)<.12; r.append((P[m,0].max()-X)*25.4)
        else: m=np.abs(P[:,0]-X)<.12; r.append((Y-P[m,1].min())*25.4)
    print(nom,"exterieur, mm (+ = dehors)",np.round(r,0).astype(int))
    r=[]
    for (y,h) in S.SILHOUETTE_INT:
        X=y/.0254; Y=S.H_SOMMET+h/.0254
        if h>-.36: m=np.abs(P[:,1]-Y)<.12; r.append((X-P[m,0].min())*25.4)
        else: m=np.abs(P[:,0]-X)<.12; m&=P[:,1]<9; r.append((P[m,1].max()-Y)*25.4)
    print(nom,"interieur, mm",np.round(r,0).astype(int))
# 3. sections
for q in (234,236,238,239.5,241,242.5,244,246,248,250):
    t=np.linspace(-1,1,2401); P=brut(q,t); i=P[:,2].argmax(); A=P[i]; ep=[]
    for d in (.5,1,2,3,4):
        o=P[:i+1]; b=P[i:]; f=lambda Q: np.array([np.interp(d,A[2]-Q[np.argsort(-Q[:,2]),2],Q[np.argsort(-Q[:,2]),j]) for j in range(3)]); ep.append(np.linalg.norm(f(o)-f(b)))
    print("q %.1f BA"%q,A,"epaisseur a .5 1 2 3 4 in",np.round(ep,2))
