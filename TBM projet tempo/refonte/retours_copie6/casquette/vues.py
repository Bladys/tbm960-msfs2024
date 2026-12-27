# vues.py <prefixe> [neuf=x.npz (T en pouces, N, U, F finition)] [sans] [mode=jeu] [tex=dossier/ des cartes CKP_COQUE d'essai] [anim=ANIM:t@MODULE] nom=ox,oy,oz:tx,ty,tz:champ ...   (metres, repere du modele)
import sys, os, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; A=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path.insert(0,T+"refonte/exterieur/travail")
import rendu; rendu.PROJET=PR; from rendu import Scene,rend,regarde
o={k:v for k,v in (a.split("=",1) for a in A[1:] if "=" in a and ":" not in a)}; AN={}
for v in [v for v in A if v.startswith("anim=")]: a,m=v[5:].split("@"); a,t=a.split(":"); AN.setdefault(m,{})[a]=float(t)
cuir=lambda m,n,nm: not (n=="COCKPIT_COQUE" and nm=="CKP_COQUE__CUIR")
S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT"],AN,livree=None,niveau=0,dossier=PR+"model",q=int(o.get("q",2048)),garde=cuir if ("neuf" in o or "sans" in A) else None); rendu.FORCE_SOLEIL=float(o.get("soleil",0))
if "coque" in o:      # coque entiere d'essai (gltf a part)
    pass
if "neuf" in o or "sans" in A:      # l'ancienne casquette s'en va aussi de la matiere noire
    from scipy.spatial import cKDTree
    c_=np.load(T+"refonte/retours_copie6/casquette/casq_avant.npz")["T"].reshape(-1,3,3).mean(1)*.0254; k_=np.array([p["noeud"]=="COCKPIT_COQUE" and p["mat"]=="CKP_COQUE" for p in S.pieces])[S.M]; d_=cKDTree(c_).query(S.P[k_].mean(1),distance_upper_bound=3e-4)[0]; i_=np.flatnonzero(k_)[np.isfinite(d_)]; S.P[i_]=0; print("anciens triangles noirs ecartes",len(i_))
if "neuf" in o:
    z=np.load(o["neuf"]); P=z["T"].astype(float)*.0254; N=z["N"].astype(float); U=z["U"].astype(float) if "U" in z.files else np.zeros((len(P),3,2)); b=len(S.pieces); F=z["F"] if "F" in z.files else np.zeros(len(P),int); L=[]
    for f,(nm,fac,ru) in enumerate((("NEUF_CUIR",(.0137,.0130,.0159,1),.60),("NEUF_JOINT",(.004,.004,.004,1),.9),("NEUF_CACHE",(.008,.008,.009,1),.8))):
        tx="U" in z.files; x=o.get("tex"); S.pieces.append(dict(module="COCKPIT",noeud=nm,mat=nm,alb="CKP_COQUE_ALBD.PNG" if tx else None,comp="CKP_COQUE_COMP.PNG" if tx else None,norm="CKP_COQUE_NORM.PNG" if tx else None,fac=np.array((1,1,1,1.) if tx else fac),me=1 if tx else 0,ru=1 if tx else ru,deux=False,masque=False,cat=0,deb=0,n=0,prim=(-1,f)))
    S.P=np.r_[S.P,P]; S.N=np.r_[S.N,N]; S.U=np.r_[S.U,U]; S.M=np.r_[S.M,b+F]; S.C=np.r_[S.C,np.zeros(len(P),np.uint8)]
    e1,e2=S.P[:,1]-S.P[:,0],S.P[:,2]-S.P[:,0]; g=np.cross(e1,e2); l=np.linalg.norm(g,axis=1); S.A=l/2; S.G=g/(l[:,None]+1e-20); d1,d2=S.U[:,1]-S.U[:,0],S.U[:,2]-S.U[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; S.det=det; r=1/np.where(np.abs(det)<1e-14,1e-14,det); S.TA=(e1*d2[:,1:2]-e2*d1[:,1:2])*r[:,None]; S.TB=(e2*d1[:,0:1]-e1*d2[:,0:1])*r[:,None]; S.dens=np.sqrt(np.abs(det)/2/np.maximum(S.A,1e-14))
if "tex" in o:
    from PIL import Image
    p0=rendu.pyramide
    def p1(u,l,q,p0=p0):
        n=os.path.basename(u.replace("\\","/")); f=[x for x in os.listdir(o["tex"]) if x.lower()==n.lower()]
        if not f: return p0(u,l,q)
        k=(n,"essai",q)
        if k not in rendu._C:
            im=Image.open(o["tex"]+"/"+f[0]).convert("RGB"); n0=im.size[0]; im=im.resize((q,q),Image.BOX) if n0>q else im; L=[np.asarray(im)]
            while min(im.size)>8: im=im.resize((im.size[0]//2,)*2,Image.BOX); L.append(np.asarray(im))
            rendu._C[k]=(L,n0)
        return rendu._C[k]
    rendu.pyramide=p1
if "grain" in o:      # grain=1 : carreau de detail applique, a l'echelle (le rendu de base ne le montre pas)
    from PIL import Image; import json
    DT=T+"refonte/commun/details/"; CO={k:x["cote_mm"] for k,x in json.load(open(DT+"details.json")).items()}; CO["CASQUETTE"]=96.0; FO=dict(CUIR=1.0,GARNITURE=.45,CASQUETTE=1.0); Pd={}
    def tuile(g):
        if g not in Pd:
            f=T+"refonte/retours_copie6/casquette/grain/" if g=="CASQUETTE" else DT; im=np.asarray(Image.open(f+"TBM960_DETAIL_%s_NORM.png"%g).convert("RGB")).astype(np.float32)/127.5-1; L=[im]
            while L[-1].shape[0]>4: a=L[-1]; L.append((a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4)
            Pd[g]=L
        return Pd[g]
    pyr0=rendu.pyr
    def pyr1(S,nom,uv,lod,q,pyr0=pyr0):
        if "#" not in str(nom): return pyr0(S,nom,uv,lod,q)
        b,g,e=nom.split("#"); y=pyr0(S,b,uv,lod,q); L=tuile(g); e=float(e); n0=L[0].shape[0]; ni=np.clip(np.log2(n0)-(lod-np.log2(e)),0,len(L)-1); d=np.zeros((len(uv),2))
        for dn,w in ((0,1-ni%1),(1,ni%1)):
            k=np.minimum(np.floor(ni).astype(int)+dn,len(L)-1)
            for j in np.unique(k):
                s=k==j; a=L[j]; n=a.shape[0]; p=(uv[s]*e%1)*n-.5; i=np.floor(p).astype(int); f=p-i; g4=lambda dx,dy: a[(i[:,1]+dy)%n,(i[:,0]+dx)%n,:2]; d[s]+=w[s][:,None]*((g4(0,0)*(1-f[:,:1])+g4(1,0)*f[:,:1])*(1-f[:,1:])+(g4(0,1)*(1-f[:,:1])+g4(1,1)*f[:,:1])*f[:,1:])
        y=y.copy(); y[:,:2]+=d*.5*FO[g]; return y
    rendu.pyr=pyr1
    for p in S.pieces:
        if p["mat"]=="NEUF_CUIR" and p["norm"]: p["norm"]+="#CASQUETTE#%f"%(4096/1.1/96)
        elif p["noeud"]=="COCKPIT_COQUE" and p["mat"]=="CKP_COQUE__CUIR": p["norm"]+="#CUIR#22.48"
W,H=(int(x) for x in o.get("taille","1200x800").split("x"))
for v in A[1:]:
    if v.startswith("anim=") or ":" not in v: continue
    n,r=v.split("=",1); p,t,c=r.split(":"); rend(S,regarde(tuple(map(float,p.split(","))),tuple(map(float,t.split(","))),float(c)),W,H,A[0]+n+".jpg",mode=o.get("mode","jeu"),ombres=False,expo=float(o.get("expo",1.5)),soleil=(-.3,.7,-.6)); print(n,flush=True)
