# -*- coding: utf-8 -*-
"""Rendu par points du fichier exporte (glTF, textures du simulateur), sans Blender : les faces vues de dos (invisibles dans le simulateur) sortent en magenta."""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_ouvrants")
from g import *
from PIL import Image
import time
Image.MAX_IMAGE_PIXELS=None
PROJ=SP+"avion/revue3/projet/"; T_=SP+"avion/revue3/travail_ouvrants/"
_tx={}
def tex(nom, k):
    c=(nom,k)
    if c not in _tx:
        p=PROJ+"texture/%s_%s.png"%(nom,k); 
        try: im=Image.open(p); im=im.convert("RGBA" if k=="ALBD" else "RGB"); _tx[c]=np.asarray(im)
        except Exception: _tx[c]=None
    return _tx[c]
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
class Scene:
    def __init__(s, fichiers=("FUSELAGE",)):
        s.f=[F(PROJ+"model/TBM960_%s_LOD0.gltf"%n) for n in fichiers]; s.cache={}
        s.im={}
    def images(s,f,mat):
        m=f.g["materials"][mat]; p=m.get("pbrMetallicRoughness",{}); r={}
        for k,t in (("ALBD",p.get("baseColorTexture")),("COMP",p.get("metallicRoughnessTexture") or m.get("occlusionTexture"))):
            if t is not None:
                tx=f.g["textures"][t["index"]]; src=tx.get("source"); 
                if src is None: src=list(tx.get("extensions",{}).values())[0]["source"]
                u=f.g["images"][src]["uri"].split("/")[-1]; r[k]=u.rsplit("_",1)[0]
        return r,p.get("baseColorFactor",[1,1,1,1]),m.get("doubleSided",False),m.get("alphaMode","OPAQUE"),m["name"]
    def triangles(s, etat, sauf=(), seul=None):
        """liste de (P[n,3,3] pouces, N[n,3,3], UV[n,3,2], materiau, noeud)"""
        L=[]
        for f in s.f:
            A={}
            for an,t in etat.items():
                if any(a["name"]==an for a in f.g["animations"]): A.update(f.anim(an,t))
            for i,n in enumerate(f.g["nodes"]):
                if "mesh" not in n: continue
                if n["name"].startswith(tuple(sauf)) if sauf else False: continue
                if seul and not n["name"].startswith(tuple(seul)): continue
                if n["name"].startswith("GPU_CABLE") and etat.get("TRAPPE_GPU",0)<.7: continue
                W=f.monde(i,A)
                for ip,p in enumerate(f.g["meshes"][n["mesh"]]["primitives"]):
                    c=(id(f),n["mesh"],ip)
                    if c not in s.cache:
                        at=p["attributes"]; s.cache[c]=(f.acc(at["POSITION"])[:,:3].astype(float),f.acc(at["NORMAL"])[:,:3].astype(float),f.acc(at["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in at else None,f.acc(p["indices"]).ravel().reshape(-1,3).astype(int),(f.acc(at["JOINTS_0"]).astype(int),f.acc(at["WEIGHTS_0"]).astype(float)) if "JOINTS_0" in at else None)
                    P,N,UV,I,J=s.cache[c]
                    if J is not None and "skin" in n:
                        sk=f.g["skins"][n["skin"]]; IB=f.acc(sk["inverseBindMatrices"]).reshape(-1,4,4).transpose(0,2,1); MM=np.array([f.monde(j,A)@IB[k] for k,j in enumerate(sk["joints"])]); w=J[1]/J[1].sum(1,keepdims=True); M=(MM[J[0]]*w[:,:,None,None]).sum(1); Pw=np.einsum("nij,nj->ni",M[:,:3,:3],P)+M[:,:3,3]; Nw=np.einsum("nij,nj->ni",M[:,:3,:3],N)
                    else: Pw=P@W[:3,:3].T+W[:3,3]; Nw=N@W[:3,:3].T
                    L.append((Pw[I]/.0254,Nw[I],UV[I] if UV is not None else np.zeros((len(I),3,2)),(f,p["material"]),n["name"]))
        return L
    def vue(s, nom, centre, d, large, focale=70, ratio=.7, L=1000, soleil=(.75,.60,.45), etat={}, sauf=(), seul=None, dos=True, mode="rendu", pas=.8):
        t0=time.time(); H=int(L*ratio); c=np.array(centre,float); z=np.array(d,float); z/=np.linalg.norm(z); x=np.cross((0,1,0),z); x=x/np.linalg.norm(x) if np.linalg.norm(x)>1e-3 else np.array((1.,0,0)); y=np.cross(z,x); cam=c+z*large*focale/36; k=focale/36*L; so=np.array(soleil,float); so/=np.linalg.norm(so); pres=.02*large*focale/36
        ZB=np.full(L*H,1e9,np.float32); IM=np.zeros((L*H,3),np.float32)+np.array((.35,.42,.52),np.float32); QUI=np.full(L*H,-1,np.int32); noms=[]
        for P,N,UV,(f,mi),nn in s.triangles(etat,sauf,seul):
            ims,fac,ds,am,mn=s.images(f,mi)
            if mn in ("TBM960_HUBLOTS","TBM960_PARE_BRISE","TBM960_GLACE_FEUX"): continue
            V=P-cam; X=V@x; Y=V@y; Z=-(V@z); m=(Z.min(1)>pres)
            if not m.any(): continue
            P,N,UV,X,Y,Z=P[m],N[m],UV[m],X[m],Y[m],Z[m]; sx=L/2+k*X/Z; sy=H/2-k*Y/Z; m=(sx.max(1)>0)&(sx.min(1)<L)&(sy.max(1)>0)&(sy.min(1)<H)
            if not m.any(): continue
            P,N,UV,X,Y,Z,sx,sy=[q[m] for q in (P,N,UV,X,Y,Z,sx,sy)]; iz=1/Z
            e=np.maximum.reduce([np.hypot(sx[:,i]-sx[:,j],sy[:,i]-sy[:,j]) for i,j in ((0,1),(1,2),(2,0))]); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); back=(g*(cam-P[:,0])).sum(1)<0; ii=len(noms); noms.append((nn,mn))
            def pose(tt,Bk,ip):
                """tt triangle, Bk barycentriques a l ecran, ip pixel"""
                w=Bk*iz[tt]; zz=1/w.sum(1); Bp=w*zz[:,None]; o=np.lexsort((zz,ip)); ip=ip[o]; pr=np.r_[True,ip[1:]!=ip[:-1]]; o=o[pr]; ip=ip[pr]; zz=zz[o].astype(np.float32); m=zz<ZB[ip]
                if not m.any(): return
                o,ip,zz=o[m],ip[m],zz[m]; tt=tt[o]; Bp=Bp[o]; uv=(UV[tt]*Bp[:,:,None]).sum(1); nr=(N[tt]*Bp[:,:,None]).sum(1); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9); bk=back[tt]
                col=np.ones((len(tt),3),np.float32)*np.array(fac[:3],np.float32)*.8; ao=np.ones(len(tt),np.float32); me=np.zeros(len(tt),np.float32); al=np.ones(len(tt),np.float32)
                if "ALBD" in ims:
                    A=tex(ims["ALBD"],"ALBD")
                    if A is not None: h,w_=A.shape[:2]; q=A[(uv[:,1]%1*h).astype(int)%h,(uv[:,0]%1*w_).astype(int)%w_]; col=lin(q[:,:3].astype(np.float32)/255); al=q[:,3]/255.
                if "COMP" in ims:
                    A=tex(ims["COMP"],"COMP")
                    if A is not None: h,w_=A.shape[:2]; q=A[(uv[:,1]%1*h).astype(int)%h,(uv[:,0]%1*w_).astype(int)%w_].astype(np.float32)/255; ao=q[:,0]; me=q[:,2]
                if mode=="ao": sh=np.repeat(ao[:,None],3,1)
                else:
                    amb=np.clip(.42+.30*nr[:,1],.08,1); dif=np.clip(nr@so,0,1); sh=col*(ao*amb+dif*1.4)[:,None]; sh=np.where(me[:,None]>.5,sh*.8+.05*ao[:,None],sh)
                if dos and not ds: sh=np.where(bk[:,None],np.array((1.,0,1.),np.float32),sh)
                if am!="OPAQUE":
                    m=al>.5; ip,zz,sh=ip[m],zz[m],sh[m]
                ZB[ip]=zz; IM[ip]=sh; QUI[ip]=ii
            ng=np.maximum(1,np.ceil(e/pas)); nu=(2**np.ceil(np.log2(ng))).astype(int)
            for q in np.unique(nu[nu<=16]):
                idx=np.where(nu==q)[0]; i,j=np.meshgrid(np.arange(q),np.arange(q),indexing="ij"); u=(i+.5)/q; v=(j+.5)/q; r=u+v>1; u,v=np.where(r,1-u,u).ravel(),np.where(r,1-v,v).ravel(); B=np.stack([1-u-v,u,v],1); lot=max(1,int(1.5e6//len(B)))
                for a in range(0,len(idx),lot):
                    t=idx[a:a+lot]; px=sx[t]@B.T; py=sy[t]@B.T; ok=(px>=0)&(px<L)&(py>=0)&(py<H)
                    if ok.any(): tt=np.repeat(t[:,None],len(B),1)[ok]; bb=np.broadcast_to(np.arange(len(B)),ok.shape)[ok]; pose(tt,B[bb],py[ok].astype(int)*L+px[ok].astype(int))
            for t in np.where(nu>16)[0]:
                x0,x1=int(max(0,np.floor(sx[t].min()))),int(min(L-1,np.ceil(sx[t].max()))); y0,y1=int(max(0,np.floor(sy[t].min()))),int(min(H-1,np.ceil(sy[t].max())))
                if x1<x0 or y1<y0: continue
                gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); a,b,c_=[(sx[t,i],sy[t,i]) for i in range(3)]; dt=(b[1]-c_[1])*(a[0]-c_[0])+(c_[0]-b[0])*(a[1]-c_[1])
                if abs(dt)<1e-9: continue
                l0=((b[1]-c_[1])*(gx-c_[0])+(c_[0]-b[0])*(gy-c_[1]))/dt; l1=((c_[1]-a[1])*(gx-c_[0])+(a[0]-c_[0])*(gy-c_[1]))/dt; l2=1-l0-l1; m=(l0>=0)&(l1>=0)&(l2>=0)
                if m.any(): pose(np.full(m.sum(),t),np.stack([l0[m],l1[m],l2[m]],1),(gy[m].astype(int))*L+gx[m].astype(int))
        im=IM.reshape(H,L,3); out=(im if mode=="ao" else srgb(im*.95))*255; Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(T_+nom+".png"); mg=(im[:,:,0]>.99)&(im[:,:,1]<.01)&(im[:,:,2]>.99); q=QUI.reshape(H,L)[mg]; print(nom,"%.1f s, pixels vus de dos : %d"%(time.time()-t0,mg.sum()),{noms[i]:int(n) for i,n in sorted(zip(*np.unique(q,return_counts=True)),key=lambda v:-v[1])[:6]} if len(q) else "",flush=True); s.QUI,s.noms,s.ZB=QUI.reshape(H,L),noms,ZB.reshape(H,L)
