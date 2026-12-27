# voir.py <prefixe> [cas] [pb=npz] [jeu] [mode=..] nom=o:t:champ[:LxH] ... : copie 6 assemblee (lue seulement), casquette neuve (pose.npz + cartes posees) si "cas", tour de pare-brise d'essai si pb=
# ecrit <nom>.png (jeu) et <nom>_p.png (une couleur par piece, legende). sans=NOEUD,..
import sys, os, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; S0=sys.argv[1]; A=sys.argv[2:]; sys.argv=sys.argv[:1]; sys.path.insert(0,T+"refonte/exterieur/travail")
import rendu; rendu.PROJET=PR; from rendu import Scene,rend,regarde
from PIL import Image,ImageDraw,ImageFont
from scipy.spatial import cKDTree
o={k:v for k,v in (a.split("=",1) for a in A if "=" in a and ":" not in a)}; C=T+"refonte/retours_copie6/casquette/"; Q=T+"refonte/retours_copie6/parois/"; SANS=tuple(x for x in o.get("sans","").split(",") if x)
g_=lambda m,n,k: not (SANS and n.startswith(SANS))
if "cab" in o:      # modele de cabine d'essai
    M0=rendu.Modele; rendu.Modele=lambda f,*a: M0(o["cab"]+"/"+os.path.basename(f) if "TBM960_CABINE" in f else f,*a)
S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT"],{},livree=None,niveau=0,dossier=PR+"model",q=2048,garde=g_); rendu.FORCE_SOLEIL=0.
def ajoute(nm,P,N,U=None,fac=(1,1,1,1.),ru=1,me=0,alb=None,comp=None,norm=None,module="CABINE"):
    S.pieces.append(dict(module=module,noeud=nm,mat=nm,alb=alb,comp=comp,norm=norm,fac=np.array(fac,float),me=me,ru=ru,deux=False,masque=False,cat=0,deb=0,n=0,prim=(-1,0)))
    S.P=np.r_[S.P,P]; S.N=np.r_[S.N,N]; S.U=np.r_[S.U,np.zeros((len(P),3,2)) if U is None else U]; S.M=np.r_[S.M,np.full(len(P),len(S.pieces)-1)]; S.C=np.r_[S.C,np.zeros(len(P),np.uint8)]
def vide(c,k,d=3e-4): i=np.flatnonzero(k); h=cKDTree(c).query(S.P[i].mean(1),distance_upper_bound=d)[0]; S.P[i[np.isfinite(h)]]=0; return int(np.isfinite(h).sum())
mat=np.array([p["mat"] for p in S.pieces]); noe=np.array([p["noeud"] for p in S.pieces])
if "cas" in A:
    print("ancienne casquette, triangles ecartes",vide(np.load(C+"casq_avant.npz")["T"].reshape(-1,3,3).mean(1)*.0254,((noe=="COCKPIT_COQUE")&np.isin(mat,("CKP_COQUE","CKP_COQUE__CUIR")))[S.M])); z=np.load(C+"pose.npz")
    # les cartes de la coque ont change avec la casquette : lues dans la zone coque pour elle seule
    p0=rendu.pyramide
    def p1(u,l,q):
        if not u.startswith("NEUF_"): return p0(u,l,q)
        if (u,q) not in rendu._C:
            im=Image.open(T+"cockpit_d/zones/coque/sortie/texture/"+u[5:]).convert("RGB"); n0=im.size[0]; im=im.resize((q,q),Image.BOX) if n0>q else im; L=[np.asarray(im)]
            while min(im.size)>8: im=im.resize((im.size[0]//2,)*2,Image.BOX); L.append(np.asarray(im))
            rendu._C[(u,q)]=(L,n0)
        return rendu._C[(u,q)]
    rendu.pyramide=p1
    for f in np.unique(z["F"]): k=z["F"]==f; ajoute("CASQUETTE_%d"%f,z["T"][k].astype(float)*.0254,z["N"][k].astype(float),z["U"][k].astype(float),me=1,alb="NEUF_CKP_COQUE_ALBD.png",comp="NEUF_CKP_COQUE_COMP.png",norm="NEUF_CKP_COQUE_NORM.png",module="COCKPIT")
if "pb" in o:
    # l'ancien tour (faces de fus1 reconnues par leur centre) s'en va, l'essai prend sa place : garniture sable ou noir de joint, sans carte
    z=np.load(Q+"v/pb.npz"); k=np.array([m.startswith("TBM960_CABINE_PAROIS") for m in mat]+[False]*(len(S.pieces)-len(mat)))[S.M]; print("anciens triangles",[vide(z["mod/PP6_PARE_BRISE_%s|v"%c][z["mod/PP6_PARE_BRISE_%s|t"%c]].mean(1)*.0254,k,8e-4) for c in "GD"])
    z=np.load(o["pb"]); E=z["E"]
    for nm,h,fac,ru in (("PB_GARNITURE",True,(.60,.53,.42,1),.58),("PB_JOINT",False,(.012,.012,.012,1),.8)): k=E==h; ajoute(nm,z["P"][k].astype(float)*.0254,z["N"][k].astype(float),fac=fac,ru=ru)
e1,e2=S.P[:,1]-S.P[:,0],S.P[:,2]-S.P[:,0]; g=np.cross(e1,e2); l=np.linalg.norm(g,axis=1); S.A=l/2; S.G=g/(l[:,None]+1e-20); d1,d2=S.U[:,1]-S.U[:,0],S.U[:,2]-S.U[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; S.det=det; r=1/np.where(np.abs(det)<1e-14,1e-14,det); S.TA=(e1*d2[:,1:2]-e2*d1[:,1:2])*r[:,None]; S.TB=(e2*d1[:,0:1]-e1*d2[:,0:1])*r[:,None]; S.dens=np.sqrt(np.abs(det)/2/np.maximum(S.A,1e-14))
F=ImageFont.truetype("arial.ttf",15); pal=np.random.default_rng(3).uniform(.15,.95,(len(S.pieces),3))
for a in A:
    if ":" not in a: continue
    n,r=a.split("="); r=r.split(":"); W,H=map(int,r[3].split("x")) if len(r)>3 else (1200,800); K=regarde(tuple(map(float,r[0].split(","))),tuple(map(float,r[1].split(","))),float(r[2]))
    if o.get("mode")!="piece": rend(S,K,W,H,S0+n+".png",mode=o.get("mode","jeu"),ombres=False,expo=1.5,ss=int(o.get("ss",1)))
    if "jeu" not in A:
        im2,X,Z=rend(S,K,W,H,None,mode="piece"); u,k=np.unique(X,return_counts=True); d=ImageDraw.Draw(im2); y=5
        for i,m in sorted(zip(u,k),key=lambda e:-e[1])[:20]:
            if i<0: continue
            p=S.pieces[i]; x=pal[i]; x=x*(1+x/2.2)/(1+x); d.rectangle((5,y,25,y+14),fill=tuple(int(v) for v in 255*np.clip(x,0,1)**(1/2.2))); d.text((30,y-1),"%s %s [%s] %d"%(p["module"][:4],p["noeud"],p["mat"],m),fill="white",font=F,stroke_width=2,stroke_fill="black"); y+=18
        im2.save(S0+n+"_p.png")
    print(n,flush=True)
