# -*- coding: utf-8 -*-
"""borde_plafond.py : dents noires au bord du panneau superieur. La tranche de la levre creme de la coque (3 mm, v -2,8 et 58,9 du plan « superieur ») est peinte en noir dans le meme ilot que le creme : la limite des deux couleurs passe en biais dans les pixels, pile sur l'arete, et fait un escalier. Peint la tranche en creme ; l'arete du maillage redevient le bord, droit.
borde_plafond.py <modele TBM960_COCKPIT_LOD0.gltf> <CKP_COQUE_ALBD.png> <CKP_COQUE_COMP.png> <dossier de sortie>      (rien n'est ecrit ailleurs)"""
import sys,os,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/avion/src",T+"cockpit_d/socle"]
import gltf_np as G, repere as R; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy import ndimage as ND
f,al,co,so=sys.argv[1:5]; B=R.PLANS["superieur"]; d=G.Modele(f); j=d.j; A=np.array(Image.open(al).convert("RGB")); K=np.array(Image.open(co).convert("RGB")); n=A.shape[0]; M=np.zeros((n,n),bool); nt=0
for no,(i,k),mat,X,I in d.morceaux():
    if mat["name"]!="CKP_COQUE__GARNITURE": continue
    H=X/.0254; g=(H[:,1]>28.5)&(H[:,2]>-136)&(H[:,2]<-128.5)&(abs(H[:,0])<12.6); q=np.full((len(H),3),np.nan); q[g]=[B.uv(p) for p in H[g]]
    p=j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; a=j["accessors"][p["TEXCOORD_0"]]; bv=j["bufferViews"][a["bufferView"]]; o=bv.get("byteOffset",0)+a.get("byteOffset",0); ct={5126:np.float32,5123:np.float16}[a["componentType"]]; uv=np.frombuffer(d.b,ct,a["count"]*2,o).reshape(-1,2).astype(float); t=I[g[I].all(1)]; P=q[t]
    s=(P[...,2].min(1)<-.6)&(P[...,2].max(1)>-1.6)&(P[...,2].max(1)<3)&(P[...,1].min(1)>-4)&(P[...,1].max(1)<61.5)&(P[...,0].min(1)>-282)&(P[...,0].max(1)<286)     # la tranche seule : un pied sous la tole
    for U in uv[t[s]]:
        x,y=U[:,0]*n-.5,U[:,1]*n-.5; a0,b0,c0,d0=int(x.min())-2,int(x.max())+4,int(y.min())-2,int(y.max())+4; gx,gy=np.meshgrid(np.arange(a0,b0),np.arange(c0,d0)); D=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(D)<1e-9: continue
        w=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/D; r=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/D; M[c0:d0,a0:b0]|=(w>=-.01)&(r>=-.01)&(w+r<=1.01); nt+=1
M=ND.binary_dilation(M,np.ones((3,3)),2); noir=M&(A.astype(int).sum(2)<330); creme=ND.binary_dilation(noir,np.ones((3,3)),6)&(A.astype(int).sum(2)>480); print(nt,"triangles de tranche,",int(noir.sum()),"pixels noirs repeints ; creme",np.median(A[creme],0))
y,x=ND.distance_transform_edt(~creme,return_distances=False,return_indices=True); A[noir]=A[y[noir],x[noir]]; e=n//K.shape[0]; m=K.shape[0]; nk=noir.reshape(m,e,m,e).any((1,3)); ck=creme.reshape(m,e,m,e).all((1,3))&~nk; y,x=ND.distance_transform_edt(~ck,return_distances=False,return_indices=True); K[nk,1]=K[y[nk],x[nk],1]; K[nk,2]=K[y[nk],x[nk],2]; os.makedirs(so,exist_ok=True)
for a,b in ((A,"CKP_COQUE_ALBD.png"),(K,"CKP_COQUE_COMP.png")): Image.fromarray(a).save(so+"/"+b+".neuf","PNG",compress_level=5); os.replace(so+"/"+b+".neuf",so+"/"+b)
