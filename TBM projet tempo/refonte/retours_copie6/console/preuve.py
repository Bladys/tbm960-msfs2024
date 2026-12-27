# preuve de la tache : rouge de la carte de zone, de la carte exportee, et lumiere d'ensemble, remis a plat sur les levres (u, longueur d'arc) de CONSOLE_DOS
import sys,json,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"cockpit_d/zones/console/outils",T+"refonte/avion/src"]
import gltf_np as G; from PIL import Image; from cotes import I_PONT,app,VC,NC,RA,PENTE; Image.MAX_IMAGE_PIXELS=None
d=G.Modele(T+"cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf"); j=d.j; WM=d.mondes(None); Vv=[];Uu=[]
for n,(i,k),mat,X,I in d.morceaux():
    if not str(mat.get("name")).startswith("CKP_CONSOLE") or n.startswith("CON_0"): continue
    p=j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; a=j["accessors"][p["TEXCOORD_0"]]; bv=j["bufferViews"][a["bufferView"]]; o=bv.get("byteOffset",0)+a.get("byteOffset",0); ct={5126:np.float32,5123:np.float16}[a["componentType"]]; uv=np.frombuffer(d.b,ct,a["count"]*2,o).reshape(-1,2).astype(float)
    q=app(I_PONT,X/.0254); r=q-[0,VC,NC]; R=np.hypot(r[:,1],r[:,2]); th=np.degrees(np.arctan2(-r[:,1],r[:,2])); P=np.c_[q[:,0],th]; g=((abs(q[I][...,0])<17.5)&(R[I]>RA-8)&(R[I]<RA-2.9)).all(1); Vv.append(P[I[g]]); Uu.append(uv[I[g]]); print(n,mat["name"],int(g.sum()))
V=np.vstack(Vv); U=np.vstack(Uu); H,W=900,400; S={}
C={"zone":np.asarray(Image.open(T+"cockpit_d/zones/console/sortie/texture/CKP_CONSOLE_COMP.png"))[...,0],"exportee":np.asarray(Image.open(T+"cockpit_d/integration/final/projet/texture/CKP_CONSOLE_COMP.png"))[...,0]}; L=np.load(T+"cockpit_d/socle/ensemble/console.npy").astype(np.float32); C["lumiere"]=np.clip(L/.12*255,0,255).astype(np.uint8); C["nul"]=np.where(L>0,255,0).astype(np.uint8)
O={k:np.zeros((H,W),np.uint8) for k in C}; x=(V[...,0]+17.5)/35*W; y=(V[...,1]+45)/85*H
for t in range(len(V)):
    a0,a1,b0,b1=int(max(0,x[t].min())),int(min(W,x[t].max()+2)),int(max(0,y[t].min())),int(min(H,y[t].max()+2)); X,Y=np.meshgrid(np.arange(a0,a1),np.arange(b0,b1)); D=(x[t,1]-x[t,0])*(y[t,2]-y[t,0])-(x[t,2]-x[t,0])*(y[t,1]-y[t,0])
    if abs(D)<1e-6 or a1<=a0 or b1<=b0: continue
    A=((X-x[t,0])*(y[t,2]-y[t,0])-(x[t,2]-x[t,0])*(Y-y[t,0]))/D; B=((x[t,1]-x[t,0])*(Y-y[t,0])-(X-x[t,0])*(y[t,1]-y[t,0]))/D; m=(A>=-.01)&(B>=-.01)&(A+B<=1.01); w=(1-A-B)[...,None]*U[t,0]+A[...,None]*U[t,1]+B[...,None]*U[t,2]
    for k,c in C.items(): h=c.shape[0]; O[k][b0:b1,a0:a1][m]=c[(w[m][:,1]%1*h).astype(int)%h,(w[m][:,0]%1*h).astype(int)%h]
Image.fromarray(np.hstack([np.pad(O[k],((0,0),(0,8)),constant_values=128) for k in ("zone","exportee","lumiere","nul")])).save(T+"refonte/retours_copie6/console/preuve.png"); print({k:(int(np.median(v[v>0])),int(v.min())) for k,v in O.items()}, "arc: haut = avant (th -45), bas = arriere (th 40) ; ralenti th 15")
