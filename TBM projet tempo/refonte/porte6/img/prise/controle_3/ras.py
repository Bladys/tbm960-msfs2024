import pickle,sys,numpy as np
T_="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T_+"refonte/porte6/src"); sys.dont_write_bytecode=True
import peau as K
from PIL import Image, ImageDraw
R=pickle.load(open("porte.pkl","rb")); M=pickle.load(open("meca.pkl","rb"))
FIXE_M={"PP_CADRE","PP_CADRE_JOINT","PP_CADRE_VIS","PP_FERRURES_CADRE","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_GACHES","PP_BAGUE_PICOTS","PP_CORDON","PP_CORDON_BAS"}
COL={"z_sable":(.80,.755,.67),"z_cuir_paroi":(.65,.6,.53),"z_moule_paroi":(.65,.6,.53),"noir_mat":(.035,.035,.035),"joint_noir":(.02,.02,.02),"garniture_noire":(.05,.05,.05),"noir_brillant":(.04,.04,.04),"plastique_noir":(.04,.04,.04),"couture":(.3,.25,.2),"inox":(.5,.5,.52),"chrome":(.6,.6,.62),"alu_poli_ext":(.55,.55,.57),"visserie":(.35,.35,.36),"vitre":(.2,.3,.35),"rouge_vif":(.6,.03,.02),"vert_vif":(.05,.45,.1),"cadre_porte_gris":(.4,.4,.4)}
def porte_mobile(nom,o):
    if nom in M: return nom not in FIXE_M
    return (o["g"] or "").startswith("PP_") or o["g"]=="PORTE_PILOTE" or nom.startswith("ETIQUETTE_")
UVD=pickle.load(open("uv_etiq.pkl","rb"))
def scene(ouv=0.0, decor=True, sans=(), seulement=None):
    L=[]
    for src in (R,M):
        for n,o in src.items():
            if n in sans or (seulement is not None and n not in seulement): continue
            V=o["v"]; N=o["tn"]; mob=porte_mobile(n,o)
            if mob and ouv: V=K.ouvre(V,ouv); N=(K.ouvre(N.reshape(-1,3)+np.array(K.AXES["PORTE_PILOTE"][0]),ouv)-np.array(K.AXES["PORTE_PILOTE"][0])).reshape(N.shape)
            col=np.array([COL.get(x,(.45,.45,.45)) for x in o["m"]])
            L.append(dict(nom=n,v=V,t=o["tv"],n=N,col=col,uv=(UVD["DECOR"] if n=="PP_ETIQUETTE_PRISE" else o["uv"]),tex=n=="PP_ETIQUETTE_PRISE"))
    if decor and seulement is None:
        D=decor_()
        for n,(P,F,N,col,mob) in D.items():
            if n in sans: continue
            if mob and ouv: A=np.array(K.AXES["PORTE_PILOTE"][0]); P=K.ouvre(P,ouv); N=K.ouvre(N+A,ouv)-A
            F=np.array(F); tri=[]
            for f in F:
                f=[i for i in f if i>=0]
                for k in range(1,len(f)-1): tri.append((f[0],f[k],f[k+1]))
            tri=np.array(tri)
            L.append(dict(nom=n,v=P,t=tri,n=N[tri],col=np.tile(col,(len(tri),1)),uv=None,tex=False,glace=n.startswith("glace")))
    return L
_D={}
def decor_():
    if _D: return _D
    st=lambda c,p: c.a(c.stations(p)); po=K.C("porte_pilote"); v=K.verre("vitre_porte")
    def plein(b,d):
        X,F=K.remplit(b,(50,50)); return K.exterieur(X,d), [[int(i) for i in f] for f in F], -K.normale(X,K._CX)
    r=[]; s0,s1,a0,a1=16.,72.,-200.,-100.
    for u in np.linspace(0,1,25)[:-1]: r.append((s0+(s1-s0)*u,a0))
    for u in np.linspace(0,1,40)[:-1]: r.append((s1,a0+(a1-a0)*u))
    for u in np.linspace(0,1,25)[:-1]: r.append((s1+(s0-s1)*u,a1))
    for u in np.linspace(0,1,40)[:-1]: r.append((s0,a1+(a0-a1)*u))
    _D["tole_porte"]=(*plein([st(po.decale(-3),18),st(v.decale(5),18)],0.),(.05,.07,.12),True)
    _D["tole_fus"]=(*plein([np.array(r),st(po,18),st(K.verre("F1"),18)],0.),(.05,.07,.12),False)
    _D["glace"]=(*plein([st(v.decale(5),18)],1.),(.3,.45,.55),True)
    return _D
def unit(a): return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-15)
def rend(L,oeil,cible,haut=(0,1,0),f=1.0,taille=(1200,900),soleil=(.4,.8,.3),mode="ombre",ss=2,near=.3,ciel=(.55,.7,.9),cull=False,etiq=None,ids=False):
    W,H=taille[0]*ss,taille[1]*ss; oeil=np.asarray(oeil,float); fw=unit(np.asarray(cible,float)-oeil); rt=unit(np.cross(fw,np.asarray(haut,float))); up=np.cross(rt,fw); C=np.stack([rt,up,fw]); F=f*W
    Z=np.full((H,W),np.inf); img=np.zeros((H,W,3)); idb=np.full((H,W),-1); img[:]=ciel
    # sol sombre
    yy,xx=np.mgrid[0:H,0:W]; dy=(fw[1]+rt[1]*(xx-W/2)/F-up[1]*(yy-H/2)/F); img[dy<-.05]=(.28,.28,.27)
    S=unit(np.asarray(soleil,float)); glz=[]
    for k,o in enumerate(L):
        cam=(o["v"]-oeil)@C.T
        for i,t in enumerate(o["t"]):
            P=cam[t]; 
            if (P[:,2]<near).all(): continue
            N=o["n"][i]; att=np.c_[P,N,o["v"][t]]
            if o["tex"]: att=np.c_[att,o["uv"][i]]
            if (P[:,2]<near).any():
                poly=[]
                for a in range(3):
                    A,B=att[a],att[(a+1)%3]
                    if A[2]>=near: poly.append(A)
                    if (A[2]>=near)!=(B[2]>=near): poly.append(A+(B-A)*(near-A[2])/(B[2]-A[2]))
                tris=[np.array([poly[0],poly[j],poly[j+1]]) for j in range(1,len(poly)-1)]
            else: tris=[att]
            gn=np.cross(o["v"][t[1]]-o["v"][t[0]],o["v"][t[2]]-o["v"][t[0]]); dos=gn@(oeil-o["v"][t[0]])<0
            for A in tris:
                z=A[:,2]; x=W/2+F*A[:,0]/z; y=H/2-F*A[:,1]/z
                x0,x1=max(int(np.floor(x.min())),0),min(int(np.ceil(x.max())),W-1); y0,y1=max(int(np.floor(y.min())),0),min(int(np.ceil(y.max())),H-1)
                if x1<x0 or y1<y0: continue
                d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
                if abs(d)<1e-12: continue
                gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
                l0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/d; l1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/d; l2=1-l0-l1
                m=(l0>=-1e-7)&(l1>=-1e-7)&(l2>=-1e-7)
                if not m.any(): continue
                w=np.stack([l0[m]/z[0],l1[m]/z[1],l2[m]/z[2]],1); iz=w.sum(1); zz=1/iz
                if o.get("glace"):
                    glz.append((gy[m].astype(int),gx[m].astype(int),zz)); continue
                py,px=gy[m].astype(int),gx[m].astype(int); v=zz<Z[py,px]
                if not v.any(): continue
                py,px,zz,w=py[v],px[v],zz[v],w[v]/iz[v][:,None]; Z[py,px]=zz; idb[py,px]=k
                nn=unit(w@A[:,3:6]); P3=w@A[:,6:9]; V=unit(oeil-P3)
                flip=(nn*V).sum(1)<0
                if dos: nn=np.where(flip[:,None],-nn,nn)
                col=np.tile(o["col"][i],(len(py),1))
                if o["tex"] and etiq is not None:
                    uv=w@A[:,9:11]; h_,w_=etiq.shape[:2]; ix=np.clip((uv[:,0]*w_).astype(int),0,w_-1); iy=np.clip(((1-uv[:,1])*h_).astype(int),0,h_-1); tx=etiq[iy,ix]; al=tx[:,3:]/255; col=tx[:,:3]/255*al+np.array([.8,.755,.67])*(1-al)
                lam=np.clip(nn@S,0,None); hemi=.5+.5*nn[:,1]; R_=2*(nn*V).sum(1)[:,None]*nn-V; spec=np.clip(R_@S,0,None)**20
                if mode=="rasant": c=col*(.08+1.0*lam)[:,None]+.05*spec[:,None]
                elif mode=="zebre":
                    Rr=-R_; tt=np.arctan2(R_[:,1],np.hypot(R_[:,0],R_[:,2])); c=np.tile((.5+.5*np.clip(np.sin((tt+.35*np.arctan2(R_[:,0],R_[:,2]))*22)*6,-1,1))[:,None],(1,3))
                else: c=col*(.30+.22*hemi+.55*lam+.18*np.clip((nn*V).sum(1),0,1))[:,None]+.07*spec[:,None]
                if cull and dos: c=np.tile((1.,0,1.),(len(py),1))
                img[py,px]=np.clip(c,0,1)
    if glz and mode=="ombre":
        a=np.zeros((H,W),bool)
        for py,px,zz in glz: v=zz<Z[py,px]; a[py[v],px[v]]=True
        img[a]=img[a]*.86+np.array([.55,.68,.8])*.14
    out=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).resize(taille,Image.LANCZOS)
    if ids: return out,idb,Z
    return out
ETIQ=np.asarray(Image.open("etiquette_du_blend.png").convert("RGBA")).astype(float)
CR=np.load("axes.npy")[0] if __import__("os").path.exists("axes.npy") else np.array((22.74,20.26,-127.41))
OEIL=np.array((.32,.566,-3.62))/.0254
