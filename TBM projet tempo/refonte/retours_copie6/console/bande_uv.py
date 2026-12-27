import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/avion/src",T+"cockpit_d/socle"]
import gltf_np as G; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
d=G.Modele(T+"cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf"); j=d.j
for n,(i,k),mat,X,I in d.morceaux():
    if n!="COCKPIT_COQUE" or "GARNITURE" not in mat["name"]: continue
    p=j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]; a=j["accessors"][p["TEXCOORD_0"]]; bv=j["bufferViews"][a["bufferView"]]; o=bv.get("byteOffset",0)+a.get("byteOffset",0); ct={5126:np.float32,5123:np.float16}[a["componentType"]]; uv=np.frombuffer(d.b,ct,a["count"]*2,o).reshape(-1,2).astype(float); print(a["componentType"], mat.get("pbrMetallicRoughness"))
    H=X/.0254; Q=np.array([[-5.22,31.309,-133.335],[-5.224,31.291,-133.307],[1.295,31.536,-132.874],[1.296,31.52,-132.846]])
    im=np.asarray(Image.open(T+"cockpit_d/integration/final/projet/texture/CKP_COQUE_ALBD.png").convert("RGB")); z=np.asarray(Image.open(T+"cockpit_d/zones/coque/sortie/texture/CKP_COQUE_ALBD.png").convert("RGB")); print(im.shape,(im!=z).any())
    for q in Q:
        for v in np.nonzero(np.linalg.norm(H-q,axis=1)<.003)[0]: print(q,(uv[v]*im.shape[0]).round(2))
    v=np.nonzero(np.linalg.norm(H-Q[0],axis=1)<.003)[0]
    for w in v[:3]: x,y=(uv[w]*im.shape[0]).astype(int); print("autour",x,y); print(im[y-6:y+7,x-6:x+7].sum(2)//3)
