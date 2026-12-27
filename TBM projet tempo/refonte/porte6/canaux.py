# ce que portent les images au point vu : canaux.py <sortie sans ext> o t champ [dossier projet] ; ecrit _ao, _alb, _norm (normale geometrique vs normale sommet), _mat
import sys,json,numpy as np; sys.path.insert(0,"refonte/avion/src"); import os,gltf_np as G; ESSAI=dict(e.split("=",1) for e in os.environ.get("ESSAI","").split(";") if e); from PIL import Image; Image.MAX_IMAGE_PIXELS=None
S,o,t,fov=sys.argv[1],np.array(eval(sys.argv[2]),float),np.array(eval(sys.argv[3]),float),float(sys.argv[4]); PR=sys.argv[5] if len(sys.argv)>5 else "cockpit_d/integration/final/projet"; W,H=700,555
f=t-o; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); h=np.cross(r,f); V=[];U=[];NN=[];MM=[];MA=[]
for m in (sys.argv[6].split(",") if len(sys.argv)>6 else ("FUSELAGE","PORTES","CABINE","COCKPIT")):
    d=G.Modele(PR+"/model/TBM960_%s_LOD0.gltf"%m); WM=d.mondes(None); j=d.j
    for n,(i,k),mat,X,I in d.morceaux():
        if n.startswith("TBM960_COL") or "OCCULT" in n or "COLLISION" in n or "invisible" in str(mat.get("extensions","")) or mat.get("alphaMode")=="BLEND" or "decal" in str(mat.get("extensions","")): continue
        T=X[I]; q=T-o; z=q@f; g=(z>.03).all(1); 
        if not g.any(): continue
        zz=np.maximum(z,1e-3); u=((q@r)/zz/fov+1)*W/2; w=(1-(q@h)/zz/fov*W/H)*H/2; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); g&=((N*(T[:,0]-o)).sum(1)<0)&(u.max(1)>0)&(u.min(1)<W)&(w.max(1)>0)&(w.min(1)<H)
        if not g.any(): continue
        at=j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; no=d.lit(at["NORMAL"]).astype(float)
        if "skin" not in d.N[i]: no=no@np.linalg.inv(WM[i][:3,:3])
        uv=np.zeros((len(X),2))
        if "TEXCOORD_0" in at:
            a=j["accessors"][at["TEXCOORD_0"]]; v=j["bufferViews"][a["bufferView"]]; of=v.get("byteOffset",0)+a.get("byteOffset",0); ct={5126:np.float32,5123:np.float16}[a["componentType"]]; s=v.get("byteStride",0) or np.dtype(ct).itemsize*2
            uv=np.stack([np.frombuffer(d.b,ct,2,of+e*s) for e in range(a["count"])]) if s!=np.dtype(ct).itemsize*2 else np.frombuffer(d.b,ct,a["count"]*2,of).reshape(-1,2)
        def tx(q_):
            if not q_: return None
            x=j["textures"][q_["index"]]; s=x.get("source"); s=next(iter(x["extensions"].values()))["source"] if s is None else s; return j["images"][s]["uri"].split("/")[-1]
        p=mat.get("pbrMetallicRoughness",{}); MA.append((mat["name"],tx(p.get("metallicRoughnessTexture")),tx(p.get("baseColorTexture")),p.get("baseColorFactor"),n)); V.append(T[g]); U.append(uv[I][g]); NN.append(no[I][g]); MM.append(np.full(int(g.sum()),len(MA)-1))
V,U,NN,MM=map(np.concatenate,(V,U,NN,MM)); q=V-o; z=q@f; u=((q@r)/z/fov+1)*W/2; w=(1-(q@h)/z/fov*W/H)*H/2; Z=np.full((H,W),1e9); Id=np.full((H,W),-1); BA=np.zeros((H,W,3))
for i in range(len(V)):
    a0,a1,b0,b1=max(0,int(u[i].min())),min(W,int(u[i].max())+2),max(0,int(w[i].min())),min(H,int(w[i].max())+2)
    if a0>=a1 or b0>=b1: continue
    x,y=np.meshgrid(np.arange(a0,a1),np.arange(b0,b1)); (p0,p1,p2),(s0,s1,s2)=u[i],w[i]; d_=(p1-p0)*(s2-s0)-(p2-p0)*(s1-s0)
    if abs(d_)<1e-9: continue
    A=((x-p0)*(s2-s0)-(p2-p0)*(y-s0))/d_; B=((p1-p0)*(y-s0)-(x-p0)*(s1-s0))/d_; k=(A>=0)&(B>=0)&(A+B<=1); L=np.stack([(1-A-B)/z[i,0],A/z[i,1],B/z[i,2]],-1); zz=1/(L.sum(-1)+1e-12); k&=zz<Z[b0:b1,a0:a1]; Z[b0:b1,a0:a1][k]=zz[k]; Id[b0:b1,a0:a1][k]=i; BA[b0:b1,a0:a1][k]=(L*zz[...,None])[k]
ok=Id>=0; i=Id[ok]; b=BA[ok]; uv=(U[i]*b[...,None]).sum(1); mm=MM[i]; n=(NN[i]*b[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; g=np.cross(V[i][:,1]-V[i][:,0],V[i][:,2]-V[i][:,0]); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-20
ao=np.full(len(i),255,np.uint8); al=np.full((len(i),3),200,np.uint8)
for e,(na,co,ab,fa,nd) in enumerate(MA):
    k=mm==e
    if not k.any(): continue
    for fi,dst,c in ((co,ao,0),(ab,al,slice(0,3))):
        if not fi: continue
        im=Image.open(ESSAI.get(fi,PR+"/texture/"+fi)); a=np.asarray(im.convert("RGB")); hh,ww=a.shape[:2]; dst[k]=a[(uv[k,1]%1*hh).astype(int)%hh,(uv[k,0]%1*ww).astype(int)%ww][...,c] if dst is al else a[(uv[k,1]%1*hh).astype(int)%hh,(uv[k,0]%1*ww).astype(int)%ww][...,0]
    print("%6d px %-34s %-30s %-34s AO median %d mini %d"%(k.sum(),na,co,nd[:34],np.median(ao[k]),ao[k].min())) if k.sum()>1500 else None
def ecrit(x,s): im=np.zeros((H,W)+x.shape[1:],np.uint8); im[ok]=x; Image.fromarray(im).save(S+s)
ecrit(ao,"_ao.png"); ecrit(al,"_alb.png"); ecrit(((n*.5+.5)*255).astype(np.uint8),"_nor.png"); c=(n*g).sum(1); ecrit(np.where(c<0,255,np.where(c<.7,128,0)).astype(np.uint8),"_inv.png"); print("normales a l'envers %.2f %%, tordues %.2f %%"%(100*(c<0).mean(),100*(c<.7).mean())); np.savez(S+"_id.npz",Id=Id,noms=np.array([MA[k][0]+"|"+MA[k][4] for k in MM]),P=(o+(f+0)*0),V=V)
