import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/avion/src",T+"cockpit_d/socle"]
import gltf_np as G, repere as R; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
B=R.PLANS["superieur"]; PR=T+"cockpit_d/integration/final/projet/"; d=G.Modele(PR+"model/TBM960_COCKPIT_LOD0.gltf"); j=d.j
def uvs(i,k):
    p=j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; a=j["accessors"][p["TEXCOORD_0"]]; bv=j["bufferViews"][a["bufferView"]]; o=bv.get("byteOffset",0)+a.get("byteOffset",0); ct={5126:np.float32,5123:np.float16}[a["componentType"]]; return np.frombuffer(d.b,ct,a["count"]*2,o).reshape(-1,2).astype(float)
if __name__=="__main__":
    im=np.asarray(Image.open(PR+"texture/CKP_COQUE_ALBD.png").convert("RGB"))
    for n,(i,k),mat,X,I in d.morceaux():
        H=X/.0254; g=(H[:,1]>29)&(H[:,2]>-134.6)&(H[:,2]<-129.5)&(abs(H[:,0])<11.9)
        if not g.any(): continue
        if "GRAV" in mat["name"]: print("gravures :",n,mat["name"],int(g.sum()))
        if not mat["name"].startswith("CKP_COQUE"): continue
        q=np.full((len(H),3),np.nan); q[g]=[B.uv(p) for p in H[g]]; uv=uvs(i,k); t=I[g[I].all(1)]
        c=uv[t].mean(1); col=im[(c[:,1]*4096).astype(int),(c[:,0]*4096).astype(int)].mean(1); P=q[t]; m=abs(P[...,0].mean(1)-75)<30
        for a,b in zip(P[m],col[m]):
            if (a[:,1].max()>56 and a[:,1].min()<66) or (a[:,1].min()<2 and a[:,1].max()>-8): print(mat["name"][4:],"v n",a[:,1:].round(1).tolist(),"teinte",int(b))
