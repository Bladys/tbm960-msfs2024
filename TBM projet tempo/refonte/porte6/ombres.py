"""ombres.py <projet/> <prefixe complet de sortie> <k/n> [anim=ANIM:t@MODULE ...] : OMBRES CUITES FAUSSES vues de l'interieur.
Pour chaque tete et chaque direction : ombre enregistree dans l'image (canal rouge de COMP) comparee a l'ouverture reelle autour du point (24 directions x 4 distances jusqu'a 10 cm, sur la carte de profondeur de la vue).
Suspect = image tres sombre (< 0,40) la ou la forme est degagee sur 10 cm (> 0,80). ATTENTION : un creux profond (pieds, fond de casier) est sombre a juste titre ; ce premier compte n'est qu'un repere. Ecrit <prefixe>_k.json et une image <prefixe>_<tete>_<dir>.jpg (rouge = suspect) s'il y en a plus de 3 cm2.

ombres.py marches <prefixe> [marge=0.10] : CE QUI SE VOIT VRAIMENT, sur les points vus dans les 36 vues (apres les six passages k/6) :
  Juger sur les 90 % et la part au-dela autant que sur la mediane : une cassure au creux des pieds ne pese que quelques joints.
  1. MARCHES : deux pieces voisines (cartes differentes), de meme orientation et de meme couleur, dont l'ombre differe de part et d'autre du joint. Valeurs prises entre 8 et 30 mm du joint. Verdict pour les joints poste (CKP_COQUE) / fuselage (TBM960_*).
  2. SILHOUETTES : bord franc d'ombre a l'interieur d'une meme piece plate, sans rien en contact : l'empreinte d'une piece absente ou deplacee.
Ecrit <prefixe>_marches.json.
ESSAI="CARTE.png=chemin;..." : lit une carte d'essai a la place de celle du projet (comme canaux.py). Prendre alors un prefixe neuf."""
import sys, json, os, glob, time, numpy as np
from scipy import ndimage as nd
T="H:/TBM 980/TBM 960/TBM projet tempo/"


def au_joint(D, n, a):
    """Rouge prolonge jusqu'au joint (plan ajuste sur la bande de 8 a 30 mm) : un degrade continu ne compte pas pour une marche. Borne a l'etendue mesuree plus un quart."""
    u=np.cross(n,(1,0,0) if abs(n[0])<.8 else (0,1,0)); u/=np.linalg.norm(u); w=np.cross(n,u); M=np.c_[np.ones(len(D)),D@u,D@w]; v=np.linalg.lstsq(M.T@M+np.diag((0,1e-5,1e-5)),M.T@a,rcond=None)[0][0]; lo,hi=np.quantile(a,(.02,.98)); return float(np.clip(v,max(lo-.25*(hi-lo),.03),min(hi+.25*(hi-lo),1)))


def au_joint_robuste(D, n, a):
    """Meme plan, ajuste sans les points aberrants (ponderation bicarree) : le trait de contact du joint, sombre et fin, passe dans la bande de 8 a 30 mm et tirait la droite vers le bas (0,66 entre deux cotes a 1,00)."""
    u=np.cross(n,(1,0,0) if abs(n[0])<.8 else (0,1,0)); u/=np.linalg.norm(u); w=np.cross(n,u); M=np.c_[np.ones(len(D)),D@u,D@w]; k=(np.abs(a-np.median(a))<=max(.02,2.5*1.4826*np.median(np.abs(a-np.median(a))))).astype(float)
    for _ in range(12): c=np.linalg.lstsq((M*k[:,None]).T@M+np.diag((0,1e-5,1e-5)),(M*k[:,None]).T@a,rcond=None)[0]; e=np.abs(a-M@c); t=max(.01,4.685*1.4826*np.median(e)); k=np.clip(1-(e/t)**2,0,None)**2
    b=a[k>0] if (k>0).sum()>3 else a; lo,hi=b.min(),b.max(); return float(np.clip(c[0],max(lo-.25*(hi-lo),.03),min(hi+.25*(hi-lo),1)))


def marches(S0, marge=.10):
    from scipy.spatial import cKDTree
    L=[np.load(f) for f in sorted(glob.glob(glob.escape(S0)+"_nuage_*.npz"))]; assert L, "aucun nuage : lancer d'abord les vues"; noms=[]; Q=[]
    for d in L:
        n=d["noms"].tolist(); q=np.array([noms.index(x) if x in noms else (noms.append(x) or len(noms)-1) for x in n]); Q.append(q[d["m"]])
    m=np.concatenate(Q); P,N,A,C,O=[np.concatenate([d[k] for d in L]).astype(np.float32) for k in ("P","N","ao","alb","ouv")]; v=np.unique(np.c_[np.round(P/.003).astype(np.int32),m],axis=0,return_index=True)[1]; P,N,A,C,O,m=P[v],N[v],A[v],C[v],O[v],m[v]; print("%d vues, %d points"%(sum(len(d["vues"]) for d in L),len(P)))
    carte=np.array([x.split(" | ")[2] for x in noms]); cm=carte[m]; t=cKDTree(P); R={}
    # --- marches : un point dont le plus proche voisin d'une autre carte est a moins de 6 mm
    K=np.unique(cm); G=[]
    for i,a in enumerate(K):
        ia=np.flatnonzero(cm==a); ta=cKDTree(P[ia])
        for b in K[i+1:]:
            ib=np.flatnonzero(cm==b); d,j=ta.query(P[ib],distance_upper_bound=.006); g=d<.006
            if g.sum()<8: continue
            J=(P[ib[g]]+P[ia[j[g]]])/2; NJ=N[ib[g]]; c=np.unique(np.round(J/.04).astype(int),axis=0,return_index=True)[1]; tb=cKDTree(P[ib])
            for q,n in zip(J[c],NJ[c]):
                X=[]
                for tt,ii in ((ta,ia),(tb,ib)):
                    w=ii[tt.query_ball_point(q,.030)]; r=np.linalg.norm(P[w]-q,axis=1); w=w[(r>.008)&((N[w]@n)>.85)&(np.abs((P[w]-q)@n)<.008)]; X.append(w)
                if min(map(len,X))<5: continue
                va,vb=[float(np.median(A[w])) for w in X]; ja,jb=[au_joint(P[w]-q,n,A[w]) for w in X]; ra,rb=[au_joint_robuste(P[w]-q,n,A[w]) for w in X]; ca,cb=[np.median(C[w],0) for w in X]; meme=float(np.abs(ca-cb).max()/max(ca.max(),cb.max(),.02))<.30; G.append(dict(cartes=[a,b],pieces=[noms[np.bincount(m[w]).argmax()].split(" | ")[0] for w in X],point=[round(float(x),3) for x in q],ombre=[round(va,3),round(vb,3)],ecart=round(abs(va-vb)/max(va,vb),3),au_joint=[round(ja,3),round(jb,3)],ecart_joint=round(abs(ja-jb)/max(ja,jb),3),au_joint_robuste=[round(ra,3),round(rb,3)],ecart_robuste=round(abs(ra-rb)/max(ra,rb),3),meme_couleur=bool(meme)))
    R["marches"]=sorted(G,key=lambda e:-e["ecart"]); H={}
    for e in G:
        if e["meme_couleur"]: H.setdefault(tuple(e["cartes"]),[]).append(e)
    print("MARCHES entre pieces de meme couleur (ecart relatif du rouge de part et d'autre du joint, un point tous les 4 cm)")
    for k,l in sorted(H.items(),key=lambda q:-np.median([e["ecart"] for e in q[1]])):
        x=np.array([e["ecart"] for e in l]); p=max(l,key=lambda e:e["ecart"]); print("  %-26s / %-26s %3d points, median %4.1f %%, 90 %% sous %4.1f %%, pire %3.0f %% en %s (%.2f / %.2f)"%(*[q.replace("_COMP.png","") for q in k],len(l),100*np.median(x),100*np.quantile(x,.9),100*x.max(),p["point"],*p["ombre"]))
    x=np.array([e["ecart"] for k,l in H.items() if any(q.startswith("CKP_COQUE") for q in k) and any(q.startswith("TBM960_") for q in k) for e in l])
    xj=np.array([e["ecart_joint"] for k,l in H.items() if any(q.startswith("CKP_COQUE") for q in k) and any(q.startswith("TBM960_") for q in k) for e in l])
    xr=np.array([e["ecart_robuste"] for k,l in H.items() if any(q.startswith("CKP_COQUE") for q in k) and any(q.startswith("TBM960_") for q in k) for e in l])
    for t_,c_,x_ in (("bandes de 8 a 30 mm","critere",x),("prolonge au joint, degrade retire, sans le trait de contact","critere_joint_robuste",xr),("idem, trait de contact compris : lecture brute, faussee","critere_joint",xj)):
        if len(x_): R[c_]=dict(points=len(x_),median=float(np.median(x_)),q90=float(np.quantile(x_,.9)),au_dela=float((x_>marge).mean())); print("CRITERE poste/fuselage (%s) : %d points de joint, ecart median %.1f %% (limite %.0f %%), 90 %% sous %.1f %%, %.0f %% des points au-dela -> %s"%(t_,len(x_),100*np.median(x_),100*marge,100*np.quantile(x_,.9),100*(x_>marge).mean(),"TENU" if np.median(x_)<=marge else "MANQUE"))
    # --- silhouettes : saut d'ombre sur 9 mm dans une meme piece plate et degagee des deux cotes
    i,j=t.query_pairs(.009,output_type="ndarray").T; g=(m[i]==m[j])&((N[i]*N[j]).sum(1)>.98)&(np.abs(((P[i]-P[j])*N[i]).sum(1))<.0015)&(np.abs(A[i]-A[j])>.22)&(O[i]>.85)&(O[j]>.85); s=np.unique(np.r_[i[g],j[g]]); S=[]
    if len(s):
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        e=cKDTree(P[s]).query_pairs(.015,output_type="ndarray"); n,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(s),len(s))),directed=False)
        for k in range(n):
            w=s[l==k]; lg=float(np.linalg.norm(P[w].max(0)-P[w].min(0)))
            if lg>.05 and len(w)>12: S.append(dict(piece=noms[np.bincount(m[w]).argmax()],long_cm=round(100*lg),point=[round(float(x),3) for x in np.median(P[w],0)],ombre=[round(float(x),2) for x in np.quantile(A[w],(.1,.9))]))
    R["silhouettes"]=sorted(S,key=lambda e:-e["long_cm"]); print("SILHOUETTES : %d bords francs sans contact"%len(S))
    for e in R["silhouettes"][:25]: print("  %3d cm  %-70s ombre %.2f a %.2f en %s"%(e["long_cm"],e["piece"][:70],*e["ombre"],e["point"]))
    json.dump(R,open(S0+"_marches.json","w"),ensure_ascii=False,indent=0)


if sys.argv[1]=="marches": marches(sys.argv[2],float(dict(a.split("=") for a in sys.argv[3:]).get("marge",.10))); sys.exit(0)
PR=sys.argv[1]; S0=sys.argv[2]; k0,n0=map(int,sys.argv[3].split("/")); AN=[a[5:] for a in sys.argv[4:] if a.startswith("anim=")]; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; from rendu import Scene, regarde; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
rendu.PROJET=PR; ESSAI=dict(e.split("=",1) for e in os.environ.get("ESSAI","").split(";") if e)
TETES=dict(pilote=(.32,.566,-3.62),centre_av=(.02,.62,-3.35),copilote=(-.32,.566,-3.62),bas=(.02,.25,-3.55),derriere=(.02,.70,-4.30),allee=(0,.60,-5.30))
DIRS=dict(av=(0,-.15,1),ar=(0,-.15,-1),g=(1,-.2,0),d=(-1,-.2,0),h=(.02,1,.02),b=(.02,-1,.02))
temps={}
for a in AN: x,m=a.split("@"); q,t=x.split(":"); temps.setdefault(m,{})[q]=float(t)
S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT"],temps,livree=None,niveau=0,dossier=PR+"model"); op=S.C==0; W=520; TX={}; R={}
def image(u):
    u=os.path.basename(u.replace("\\","/"))
    if u not in TX:
        f=ESSAI.get(u,PR+"texture/"+u); q=Image.open(f).convert("RGB") if os.path.exists(f) else None; TX[u]=None if q is None else np.asarray((q.getchannel(0) if "COMP" in u else q).resize((2048,2048) if "COMP" in u else (1024,1024),Image.BOX))
    return TX[u]
g=np.random.default_rng(5); H_=g.normal(size=(24,3)); H_/=np.linalg.norm(H_,axis=1,keepdims=True)
SU=S0+"_%d_%d_suivi.json"%(k0,n0); FAITES=[]; NU=[]; FN=S0+"_nuage_%d.npz"%k0; NOMS=np.array([p["noeud"]+" | "+p["mat"]+" | "+os.path.basename((p["comp"] or "sans").replace("\\","/")) for p in S.pieces])
if os.path.exists(SU) and os.path.exists(FN) and os.path.getmtime(SU)>os.path.getmtime(PR+"model/TBM960_CABINE_LOD0.gltf"):
    FAITES,R=json.load(open(SU)); d=np.load(FN); NU=[{k:d[k] for k in ("P","N","ao","alb","ouv","m")}] if len(d["P"]) else []
def garde():
    json.dump([FAITES,R],open(SU,"w")); Z={k:np.concatenate([q[k] for q in NU]) if NU else np.zeros((0,3) if k in ("P","N","alb") else 0) for k in ("P","N","ao","alb","ouv","m")}; Z["m"]=Z["m"].astype(np.int32); np.savez(FN+".neuf.npz",noms=NOMS,vues=np.array(["_".join(v) for v in FAITES]),**Z); os.replace(FN+".neuf.npz",FN)
def lance(g,K):
    for i in range(5):
        try: return S.lance(g,K,W,W)
        except AssertionError:
            if i==4: raise
            time.sleep(4)
for a,b in [(a,b) for a in TETES for b in DIRS][k0::n0]:
    if [a,b] in FAITES: continue
    o=np.array(TETES[a]); K=np.asarray(regarde(tuple(o),tuple(o+np.array(DIRS[b],float)),1.0),float); I,u,v,z=lance(op,K); fw,r=K[3:6],K[6:9]; h=np.cross(r,fw); ok=I>=0; FAITES.append([a,b])      # une vue sans faute est une vue faite
    if not ok.any(): garde(); continue
    y,x=np.nonzero(ok); t=I[ok]; Vw=fw+r*((x[:,None]+.5)/W*2-1)+h*(1-(y[:,None]+.5)/W*2); zz=z[ok]/np.linalg.norm(Vw,axis=1); z=z.copy(); z[ok]=zz; Po=o+Vw*zz[:,None];      # le lanceur de rayons rend la DISTANCE a l'oeil, pas la profondeur (corrige le 27/12 : avant, points et ouvertures etaient faux loin du centre de l'image)
    N=S.G[t].copy(); s=(N*Vw).sum(1)>0; N[s]*=-1; dos=s
    w=np.c_[1-u[ok]-v[ok],u[ok],v[ok]]; uv=np.einsum("pk,pkc->pc",w,S.U[t]); ao=np.ones(len(t)); al=np.full((len(t),3),.5); m=S.M[t]
    for k in np.unique(m):
        p=S.pieces[k]; e=m==k
        for q,dst in (("comp",ao),("alb",al)):
            im=image(p[q]) if p[q] else None
            if im is not None: n=len(im); dst[e]=im[(uv[e,1]%1*n).astype(int)%n,(uv[e,0]%1*n).astype(int)%n]/255.
        al[e]*=p["fac"][:3]
    ouv=np.zeros(len(t)); nb=np.zeros(len(t)); Zb=np.where(ok,z,1e9)
    for d in H_:
        dd=np.where(((N@d)<0)[:,None],-d,d); co=(N*dd).sum(1); bon=co>.25; lib=np.ones(len(t),bool)
        for q in (.015,.03,.06,.10):
            Q=Po+N*.002+dd*q-o; zq=Q@fw; X=((Q@r)/np.maximum(zq,1e-3)+1)*W/2; Y=(1-(Q@h)/np.maximum(zq,1e-3))*W/2; de=(zq>.02)&(X>=0)&(X<W)&(Y>=0)&(Y<W); zb=Zb[np.clip(Y,0,W-1).astype(int),np.clip(X,0,W-1).astype(int)]; lib&=~(de&(zb<zq-.004)&(zb>zq-.14))
        ouv+=lib*bon*co; nb+=bon*co
    ouv/=np.maximum(nb,1e-9); c=~dos&np.array([p["comp"] is not None for p in S.pieces])[m]&(zz<2.2); NU.append(dict(P=Po[c].astype(np.float32),N=N[c].astype(np.float32),ao=ao[c].astype(np.float32),alb=al[c].astype(np.float32),ouv=ouv[c].astype(np.float32),m=m[c]))
    f=np.flatnonzero((ao<.40)&~dos&(ouv>.80)); M=np.zeros((W,W),bool); M[y[f],x[f]]=True; M=nd.binary_opening(M,iterations=1); L,nn=nd.label(M); idx=np.full((W,W),-1); idx[y,x]=np.arange(len(t)); tot=0
    for i in range(1,nn+1):
        e=idx[L==i]; cm2=float(((2/W*zz[e])**2/np.clip(np.abs((N[e]*Vw[e]).sum(1))/np.linalg.norm(Vw[e],axis=1),.15,1)).sum()*1e4)
        if cm2<1.5: continue
        pk=S.pieces[np.bincount(m[e]).argmax()]; tot+=cm2; R.setdefault(pk["noeud"]+" | "+pk["mat"],[]).append(dict(vue=a+"_"+b,cm2=round(cm2,1),ao=round(float(ao[e].mean()),2),point=[round(float(q),3) for q in Po[e].mean(0)]))
    if tot>3:
        G=np.zeros((W,W,3),np.uint8); G[y,x]=(ao[:,None]*200+30).astype(np.uint8); G[M]=(255,0,0); Image.fromarray(G).save(S0+"_%s_%s.jpg"%(a,b),quality=88)
    garde(); print(a,b,"%.0f cm2"%tot,flush=True)
json.dump(R,open(S0+"_%d.json"%k0,"w"),ensure_ascii=False)
