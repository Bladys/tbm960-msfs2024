import sys,json,numpy as np
sys.path.insert(0,"../../avion/src"); import verifier_accord_textures as V
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
P="projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Cockpit/"
g=json.load(open(P+"model/TBM960_COCKPIT_LOD0.gltf",encoding="utf-8")); b=open(P+"model/"+g["buffers"][0]["uri"],"rb").read()
def serre(A,L):
    a=A.shape[0]*A.shape[1]; v=d=0
    for uv,tri in L:
        e=uv[tri]; s=np.abs((e[:,1,0]-e[:,0,0])*(e[:,2,1]-e[:,0,1])-(e[:,2,0]-e[:,0,0])*(e[:,1,1]-e[:,0,1]))/2*a; t=tri[(s>6)&(s<30000)]
        if len(t): v+=V.ecart(A,uv,t).sum(); d+=np.mean([V.ecart(A,uv,t,x,y).sum() for x,y in ((.01,0),(-.01,0),(0,.01),(0,-.01))])
    return v/max(d,1)
par={}
for me in g["meshes"]:
    for pr in me["primitives"]:
        n=g["materials"][pr["material"]]["name"]
        if n in("CKP_PLAFOND","CKP_COQUE","CKP_CONSOLE","CKP_SIEGES"): par.setdefault(n,[]).append((V.lire(g,b,pr["attributes"]["TEXCOORD_0"]),V.lire(g,b,pr["indices"]).reshape(-1,3).astype(np.int64)))
im={n:np.asarray(Image.open(P+"texture/%s_ALBD.png"%n).convert("RGB")) for n in par}
for n,L in par.items():
    A=im[n]; print(n,"juste %.2f"%serre(A,L),"| fausses : miroir %.2f retournee %.2f tournee %.2f decalee de 12 px %.2f"%(serre(A[:,::-1],L),serre(A[::-1],L),serre(np.rot90(A).copy(),L),serre(np.roll(A,12,1),L)),"| autres zones",["%.2f"%serre(im[k],L) for k in im if k!=n])
