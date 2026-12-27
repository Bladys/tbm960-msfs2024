"""vp.py <sortie> [ao0] [anim=ANIM:t@MODULE] [cache=NOEUD/MAT,...] [ajoute=f.npz,...] [clair=fact] nom=o:t:champ[:mode[:LxH[:px,py,pw,ph]]] ...
ajoute : npz V (n,3) m modele, F (m,3), N (m,3,3), col (m,3), ru ; dec : decor (uv,image)"""
import sys,os; T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; A=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path.insert(0,T+"refonte/exterieur/travail")
import numpy as np, rendu; rendu.PROJET=PR; from rendu import Scene,rend,regarde
S0=A[0]; ao0="ao0" in A; an={}; cache=[]; aj=[]; so=0.
for a in A[1:]:
    if a.startswith("anim="): x,m=a[5:].split("@"); x,t=x.split(":"); an.setdefault(m,{})[x]=float(t)
    if a.startswith("cache="): cache=a[6:].split(",")
    if a.startswith("ajoute="): aj=a[7:].split(",")
    if a.startswith("soleil="): so=float(a[7:])
G=lambda m,n,nm: not any((c.split("/")[0]==n and (("/" not in c) or c.split("/")[1]==nm.replace("TBM960_",""))) for c in cache)
S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT"],an,livree=None,niveau=0,dossier=PR+"model",q=2048,garde=G)
if ao0:
    f0=rendu.pyr
    def pyr(S,u,uv,lod,q):
        r=f0(S,u,uv,lod,q)
        if r is not None and "COMP" in u.upper(): r=r.copy(); r[:,0]=1
        return r
    rendu.pyr=pyr
nt=len(S.P)
for a in A:   # boite=x0,y0,z0,x1,y1,z1@NOEUD : triangles effaces
    if a.startswith("boite="):
        b,n=a[6:].split("@"); b=np.array([float(x) for x in b.split(",")]); g=((S.P.min(1)>b[:3])&(S.P.max(1)<b[3:])).all(1)&np.array([p["noeud"]==n for p in S.pieces])[S.M]; S.P[g]=S.P[g][:,:1]*0+[0,-50,0]; print("effaces",g.sum())
def perso(p):   # ALBPERSO : image de decor hors du projet
    from PIL import Image
    if not os.path.exists(p): p=p.replace("sortie/decors","montage/fus/decors")
    im=Image.open(p).convert("RGBA"); im=im.resize((2048,1024),Image.BOX); L=[np.asarray(im)]; n0=2048
    while min(im.size)>8: im=im.resize((im.size[0]//2,im.size[1]//2),Image.BOX); L.append(np.asarray(im))
    u="ALBD_"+os.path.basename(p); 
    for q in (512,1024,2048,4096): rendu._C[(u,None,q)]=(L,n0)
    return u
for f in aj:
    z=np.load(f,allow_pickle=True); 
    for i,p in enumerate(z["pieces"]):
        P=p["P"]; n=len(P); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); l=np.linalg.norm(g,axis=1)
        S.pieces.append(dict(module="AJOUT",noeud=p["nom"],mat="x",alb=(perso(p["alb"]) if p.get("alb") and "/" in p["alb"] else p.get("alb")),comp=p.get("comp"),norm=p.get("norm"),fac=np.array(p.get("col",(.8,.75,.67,1)),float),me=p.get("me",0.),ru=p.get("ru",.6),deux=False,masque=False,cat=p.get("cat",0),deb=0,n=n,prim=(0,0)))
        S.P=np.concatenate([S.P,P]); S.N=np.concatenate([S.N,p["N"]]); U=p.get("U"); U=np.zeros((n,3,2)) if U is None else U; S.U=np.concatenate([S.U,U]); S.M=np.r_[S.M,np.full(n,len(S.pieces)-1)]; S.C=np.r_[S.C,np.full(n,p.get("cat",0),np.uint8)]
e1,e2=S.P[:,1]-S.P[:,0],S.P[:,2]-S.P[:,0]; g=np.cross(e1,e2); l=np.linalg.norm(g,axis=1); S.A=l/2; S.G=g/(l[:,None]+1e-20); d1,d2=S.U[:,1]-S.U[:,0],S.U[:,2]-S.U[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; S.det=det; r=1/np.where(np.abs(det)<1e-14,1e-14,det); S.TA=(e1*d2[:,1:2]-e2*d1[:,1:2])*r[:,None]; S.TB=(e2*d1[:,0:1]-e1*d2[:,0:1])*r[:,None]; S.dens=np.sqrt(np.abs(det)/2/np.maximum(S.A,1e-14))
rendu.FORCE_SOLEIL=so
for v in A[1:]:
    if "=" not in v or v.split("=")[0] in("anim","cache","ajoute","soleil","boite"): continue
    n,r=v.split("="); r=r.split(":"); o,t=(np.array(eval("("+x+")"),float) for x in r[:2]); mo=r[3] if len(r)>3 and r[3] else "jeu"; L,H=map(int,r[4].split("x")) if len(r)>4 and r[4] else (1200,800)
    K=regarde(tuple(o),tuple(t),float(r[2])); im,Qp,Z=rend(S,K,L,H,None,mode=mo,ombres=False,expo=1.5); im.save(S0+"/"+n+".jpg",quality=93)
    if mo=="piece":
        k,c=np.unique(Qp,return_counts=True); pal=np.random.default_rng(3).uniform(.15,.95,(len(S.pieces),3))
        for a,b in sorted(zip(k,c),key=lambda q:-q[1])[:30]:
            if a>=0: ys,xs=np.nonzero(Qp==a); print(n,S.pieces[a]["module"][:4],S.pieces[a]["noeud"],S.pieces[a]["mat"].replace("TBM960_",""),b,"px",xs.min(),xs.max(),ys.min(),ys.max(),(pal[a]*255).astype(int))
    print(n,flush=True)
