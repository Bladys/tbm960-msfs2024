# -*- coding: utf-8 -*-
"""apercu.py : essai hors jeu et sans cuisson. Prend une copie du projet assemble, y remplace le casier par la piece neuve (occlusion calculee ici en numpy), la lumiere de la console par la carte sans ombre du levier (INTERPOLEE sous le levier) et la teinte de la fente. Rien n'est ecrit hors de essai/."""
import os, sys, json; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"cockpit_d/zones/planche_centre/src",T+"cockpit_d/socle",T+"refonte/avion/src"]
import numpy as np
from PIL import Image
from scipy import ndimage as ND
Image.MAX_IMAGE_PIXELS=None; C=T+"refonte/retours_copie6/console/"; X=C+"essai/projet/texture/"; Z=T+"cockpit_d/zones/"
def pose(im,f):
    im.save(X+f+".neuf","PNG"); os.replace(X+f+".neuf",X+f)          # remplace le lien, ne touche pas le fichier d'origine
def casier():
    import essai as ES, construit as CN, matieres as MA
    CN.HAUTES=False; CN.construit(); o=next(x for x in ES.OBJ if x.name=="DRO_012_FIXE"); p=o.piece; Bi=np.linalg.inv(CN.B.M()); loc=lambda q:(q@o.M[:3,:3].T+o.M[:3,3])@Bi[:3,:3].T+Bi[:3,3]
    V=loc(p.v); F=[];U=[];m=[]
    for f,u,k in zip(p.f,p.uv,p.m):
        for i in range(1,len(f)-1): F.append((f[0],f[i],f[i+1])); U.append((u[0],u[i],u[i+1])); m.append(k)
    F=np.array(F);U=np.array(U,float);m=np.array(m); il=np.round((U[...,0].mean(1)-4000)//900).astype(int); S=1080.; n=2048
    for k,i in enumerate(sorted(set(il))): g=il==i; U[g,:,0]+= -U[g,:,0].min()+4+k*200; U[g,:,1]+= -U[g,:,1].min()+4
    assert U.max()<S,U.max((0,1)); A=V[F]; N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-20; q=256; P=np.zeros((q,q,3)); Q=np.zeros((q,q,3)); ok=np.zeros((q,q),bool)
    for t in range(len(F)):
        x,y=U[t,:,0]/S*q-.5,U[t,:,1]/S*q-.5; a,b,c,d=int(max(0,x.min())),int(min(q-1,x.max()+1)),int(max(0,y.min())),int(min(q-1,y.max()+1)); D=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(D)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(a,b+1),np.arange(c,d+1)); s=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/D; r=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/D; k=(s>=-.02)&(r>=-.02)&(s+r<=1.02); P[c:d+1,a:b+1][k]=((1-s-r)[...,None]*A[t,0]+s[...,None]*A[t,1]+r[...,None]*A[t,2])[k]; Q[c:d+1,a:b+1][k]=N[t]; ok[c:d+1,a:b+1]|=k
    W=[(x_.name,(lambda v:v[np.array([(f[0],f[i],f[i+1]) for f in x_.piece.f for i in range(1,len(f)-1)])])((x_.piece.v@x_.M[:3,:3].T+x_.M[:3,3])@Bi[:3,:3].T+Bi[:3,3])) for x_ in ES.OBJ if x_.ou=="BAS" and x_.name in ("DRO_012_FIXE","DRO_012")]; W=np.vstack([w for _,w in W]); e1,e2=W[:,1]-W[:,0],W[:,2]-W[:,0]
    M=96; i=np.arange(M)+.5; ph=np.pi*(1+5**.5)*i; ct=np.sqrt(1-i/M); st=np.sqrt(i/M); H=np.stack([st*np.cos(ph),st*np.sin(ph),ct],1); I=np.argwhere(ok); esc=np.zeros(len(I)); ao=np.zeros(len(I))
    for w,(y,x) in enumerate(I):
        nn=Q[y,x]; a=np.cross(nn,[0,0,1.] if abs(nn[2])<.9 else [1.,0,0]); a/=np.linalg.norm(a); b=np.cross(nn,a); R=H[:,:1]*a+H[:,1:2]*b+H[:,2:]*nn; o_=P[y,x]+nn*.05; h=np.cross(R[:,None],e2[None]); d=(e1[None]*h).sum(-1); f=1/np.where(abs(d)<1e-12,1e-12,d); s=o_-W[:,0]; u=f*(s[None]*h).sum(-1); k=np.cross(s,e1); v=f*(R@k.T); t=f*(e2*k).sum(-1)[None]; hit=np.where((u>=0)&(v>=0)&(u+v<=1)&(t>1e-3)&(abs(d)>1e-12),t,1e9).min(1); esc[w]=(hit>1e8).mean(); ao[w]=(hit>45).mean()
    E=np.zeros((q,q));O=np.zeros((q,q)); E[ok.nonzero()]=esc; O[ok.nonzero()]=ao; idx=ND.distance_transform_edt(~ok,return_distances=False,return_indices=True); E,O=E[tuple(idx)],O[tuple(idx)]; fac=np.clip(.7*E+.3+.03,0,1)**.75; r=np.clip(np.clip(O,.12,1)*fac,8/255,1); g=lambda a:np.asarray(Image.fromarray(ND.gaussian_filter(a,.7).astype(np.float32)).resize((n,n),Image.BICUBIC)); pr=lambda a:np.asarray(Image.fromarray(a.astype(np.float32)).resize((n,n),Image.NEAREST))
    PP=[pr(P[tuple(idx)][...,c]) for c in range(3)]; Ny=pr(Q[tuple(idx)][...,1]); rr=g(r); rng=np.random.default_rng(3); b=ND.gaussian_filter(rng.standard_normal((n,n)),1.1,mode="wrap"); b/=b.std(); c=np.array(MA.F["casier"][0],float); alb=np.clip(c+b[...,None]*1.4,0,255); com=np.dstack([rr*255,np.clip(MA.F["casier"][1]*255+b*3,0,255),np.zeros((n,n))]); gx=np.gradient(b,axis=1)*.05; gy=np.gradient(b,axis=0)*.05
    # nervures du tapis, le long du plancher (le ruban de texture suit u)
    uu=np.asarray(Image.fromarray(P[tuple(idx)][...,0].astype(np.float32)).resize((n,n),Image.BILINEAR)); s=((uu-179+3.1)%6.2)-3.1; pl=(Ny>.95)&(uu>176)&(uu<349)&(PP[2]<-4)&(PP[2]>-247); h=np.clip(1-(s/1.7)**2,0,1); dh=np.where(abs(s)<1.6,-.78*s/1.7**2/np.sqrt(np.maximum(h,.08)),0); gx=gx-np.where(pl,dh,0)*np.sign(np.gradient(uu,axis=1)+1e-9); rr2=np.where(pl,rr*(.72+.28*np.sqrt(h)),rr); com[...,0]=np.clip(rr2,8/255,1)*255; L=np.sqrt(gx**2+gy**2+1); nor=np.dstack([-(-gx)/L,gy/L,1/L]); nor[...,0]=gx/L
    for a,k in ((alb,"ALBD"),(com,"COMP"),((nor*.5+.5)*255,"NORM")): pose(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),"ESSAI_CASIER_%s.png"%k)
    H3=CN.B.p; Vh=(p.v@o.M[:3,:3].T+o.M[:3,3])*.0254; T3=Vh[F]; Nf=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]); ar=np.linalg.norm(Nf,axis=1); Nf/=ar[:,None]+1e-20; key=np.round(Vh/2e-5).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); NV=np.zeros((len(F),3,3))
    for j in range(3):                                 # normales lissees a 50 degres, ponderees par l'aire
        pass
    lot={}
    for t in range(len(F)):
        for j in range(3): lot.setdefault(int(inv[F[t,j]]),[]).append(t)
    for t in range(len(F)):
        for j in range(3): k=np.array(sorted(set(lot[int(inv[F[t,j]])]))); k=k[Nf[k]@Nf[t]>.64]; w=(Nf[k]*ar[k,None]).sum(0); NV[t,j]=w/np.linalg.norm(w)
    np.savez(C+"essai/casier.npz",P=T3,N=NV,U=U/S); print("casier : %d triangles, echappement au fond %.3f, occlusion mediane %.2f mini %.2f"%(len(F),np.median(E[P[...,2]<-240]) if (P[...,2]<-240).any() else 0,np.median(r[ok]),r[ok].min()))
def console():
    import gltf_np as G, repere as R, ensemble as EN; EN.SORT=C+"essai/ensemble"; a=np.load(T+"cockpit_d/socle/ensemble/console.npy").astype(np.float32); b=np.load(C+"essai/ensemble/console.npy").astype(np.float32)
    faux=(b>0)&(a<=0)                                    # pixels noirs parce que le levier (ou rien) les couvrait
    sys.path.insert(0,Z+"console/outils"); sys.modules.pop("cotes",None); from cotes import I_PONT,app,VC,NC,RA
    d=G.Modele(T+"cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf"); j=d.j; n=a.shape[0]; pos=np.zeros((n,n),np.float32); lev=np.zeros((n,n),bool); fen=np.zeros((4096,4096),bool); alb=np.array(Image.open(Z+"console/sortie/texture/CKP_CONSOLE_ALBD.png").convert("RGB")); OR=[]
    def trie(U,n):
        for t in range(len(U)):
            x,y=U[t,:,0]*n-.5,U[t,:,1]*n-.5; a0,b0,c0,d0=int(max(0,x.min())),int(min(n-1,x.max()+1)),int(max(0,y.min())),int(min(n-1,y.max()+1)); D=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
            if abs(D)<1e-9: continue
            gx,gy=np.meshgrid(np.arange(a0,b0+1),np.arange(c0,d0+1)); s=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/D; r=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/D; yield t,(slice(c0,d0+1),slice(a0,b0+1)),(s>=-.05)&(r>=-.05)&(s+r<=1.05),s,r
    for no,(i,k),mat,XX,I in d.morceaux():
        if mat.get("name")!="CKP_CONSOLE": continue
        p=j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; ac=j["accessors"][p["TEXCOORD_0"]]; bv=j["bufferViews"][ac["bufferView"]]; o=bv.get("byteOffset",0)+ac.get("byteOffset",0); ct={5126:np.float32,5123:np.float16}[ac["componentType"]]; uv=np.frombuffer(d.b,ct,ac["count"]*2,o).reshape(-1,2).astype(float); H=XX/.0254; Hc=H[I].mean(1)
        if no=="COCKPIT_CONSOLE":
            q=app(I_PONT,H); r=q-[0,VC,NC]; Rr=np.hypot(r[:,1],r[:,2]); th=np.degrees(np.arctan2(-r[:,1],r[:,2])); g=((abs(q[I][...,0])<17.5)&(Rr[I]>RA-8)&(Rr[I]<RA-2.9)).all(1)
            for t,sl,k_,s,r_ in trie(uv[I[g]],n): e=th[I[g][t]]; w=(1-s-r_)*e[0]+s*e[1]+r_*e[2]; pos[sl][k_]=w[k_]; lev[sl]|=k_
        if no in("COCKPIT_CONSOLE","CON_005"):
            c=alb[(uv[I].mean(1)[:,1]*4096).astype(int).clip(0,4095),(uv[I].mean(1)[:,0]*4096).astype(int).clip(0,4095)].astype(int); g=(np.linalg.norm(Hc-np.array([-.069,.055,-3.045])/.0254,axis=1)<3.0)&(((c[:,0]-c[:,2]>12)&(c[:,0]<182))|((no!="CON_005")&(c.min(1)>95)&(Hc[:,1]*.0254<.075)))
            print(no,"faces dorees ou claires de la fente",int(g.sum()))
            for t,sl,k_,s,r_ in trie(uv[I[g]],4096): fen[sl]|=k_
    # soufflet : sous l'ombre du levier au repos, la lumiere est remplacee par un melange de celle d'avant et d'apres, a la meme distance de la fente
    zone=lev&(pos>-12)&(pos<27); bon=lev&~zone&(a>0); print("soufflet : pixels interpoles",int(zone.sum()),"sur",int(lev.sum())); s=14.; f=lambda k:ND.gaussian_filter((np.where(k,a,0)).astype(np.float32),s)/np.maximum(ND.gaussian_filter(k.astype(np.float32),s),1e-6); m=np.median(a[bon]); av=float(np.median(a[bon&(pos<=-12)])); ar=float(np.median(a[bon&(pos>=27)])); w=np.clip((pos+12)/39,0,1); b=np.where(zone,av*(1-w)+ar*w,b); b=np.where((b>0)&(b<=.0501)&faux&~zone,0,b); np.save(C+"essai/ensemble/console_apercu.npy",b.astype(np.float16)); os.replace(C+"essai/ensemble/console_apercu.npy",C+"essai/ensemble/console.npy")
    EN.applique(Z+"console/sortie/texture/CKP_CONSOLE_COMP.png","console",C+"essai/tex/CKP_CONSOLE_COMP.png"); co=np.array(Image.open(C+"essai/tex/CKP_CONSOLE_COMP.png").convert("RGB")); alb[fen]=(19,19,20); co[fen,1]=204; co[fen,2]=0; pose(Image.fromarray(alb),"CKP_CONSOLE_ALBD.png"); pose(Image.fromarray(co),"CKP_CONSOLE_COMP.png")
if __name__=="__main__":
    for q in sys.argv[1:]: globals()[q]()
