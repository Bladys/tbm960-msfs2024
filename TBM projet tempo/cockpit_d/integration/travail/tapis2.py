import sys; sys.path.insert(0,"travail"); from tapis import *; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
p=[p for p in j["meshes"][N[I["COCKPIT_COQUE"]]["mesh"]]["primitives"] if j["materials"][p["material"]]["name"]=="CKP_COQUE__MOQUETTE"][0]
P=acc(p["attributes"]["POSITION"])+pos("COCKPIT_COQUE"); U=acc(p["attributes"]["TEXCOORD_0"]); F=acc(p["indices"]).astype(int).reshape(-1,3); n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-20
h=n[:,1]>.95; V=np.unique(F[h]); S=np.c_[P[V][:,[0,2]],np.ones(len(V))]; M,res,_,_=np.linalg.lstsq(S,U[V],rcond=None); print("affine",M,"ecart max px",np.abs(S@M-U[V]).max()*4096)
al=np.asarray(Image.open("travail/jeu/texture/CKP_COQUE_ALBD.png").convert("RGB")).astype(float); co=np.asarray(Image.open("travail/jeu/texture/CKP_COQUE_COMP.png").convert("RGB")).astype(float)
def z(im,x0,x1,z0,z1):
    a=np.array([[x0,z0,1],[x1,z1,1]])@M*im.shape[0]; u0,u1=sorted(a[:,0]); v0,v1=sorted(a[:,1]); k=im[int(v0):int(v1)+1,int(u0):int(u1)+1]; return k.mean((0,1)).round(1),k.std((0,1)).round(1),k.shape
for nom,b in dict(trappe=(-.051,.051,-3.205,-2.94),g=(.06,.16,-3.205,-2.94),d=(-.16,-.06,-3.205,-2.94),arriere=(-.051,.051,-3.5,-3.235),g2=(.2,.3,-3.205,-2.94)).items(): print(nom,"couleur",*z(al,*b),"| ao rug met",*z(co,*b))
ca=np.asarray(Image.open("travail/jeu/texture/CKP_CONSOLE_ALBD.png").convert("RGB")); k=ca[int(.31*4096):int(.52*4096),int(.725*4096):int(.78*4096)]; print("console",k.mean((0,1)),k.std((0,1)))
kc=np.asarray(Image.open("travail/jeu/texture/CKP_CONSOLE_COMP.png").convert("RGB")); s=kc.shape[0]; k=kc[int(.31*s):int(.52*s),int(.725*s):int(.78*s)]; print("console comp",k.mean((0,1)),k.std((0,1)))
