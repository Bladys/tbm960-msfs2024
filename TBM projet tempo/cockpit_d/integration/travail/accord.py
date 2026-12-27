import sys,json,os,numpy as np,collections
sys.path.insert(0,"../../avion/src"); import verifier_accord_textures as V
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
P="projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Cockpit/"
g=json.load(open(P+"model/TBM960_COCKPIT_LOD0.gltf",encoding="utf-8")); b=open(P+"model/"+g["buffers"][0]["uri"],"rb").read()
for mat in ("CKP_PLAFOND","CKP_COQUE"):
    A=np.asarray(Image.open(P+"texture/%s_ALBD.png"%mat).convert("RGB")); S=A.shape[0]; C=collections.Counter(); T=collections.Counter(); faux=[]; tous=[]
    for n in g["nodes"]:
        if "mesh" not in n: continue
        for pr in g["meshes"][n["mesh"]]["primitives"]:
            if g["materials"][pr["material"]]["name"]!=mat: continue
            uv=V.lire(g,b,pr["attributes"]["TEXCOORD_0"]); tri=V.lire(g,b,pr["indices"]).reshape(-1,3).astype(int); e=uv[tri]; s=np.abs((e[:,1,0]-e[:,0,0])*(e[:,2,1]-e[:,0,1])-(e[:,2,0]-e[:,0,0])*(e[:,1,1]-e[:,0,1]))/2*S*S; k=(s>6)&(s<30000); tri=tri[k]
            if not len(tri): continue
            f=V.ecart(A,uv,tri); C[n["name"]]+=int(f.sum()); T[n["name"]]+=len(f); faux.append(uv[tri[f]]); tous.append(uv[tri])
    faux=np.concatenate(faux); tous=np.concatenate(tous); print(mat,len(faux),len(tous),[(n,c,T[n]) for n,c in C.most_common(12)])
    # decalages : la vraie position doit etre nettement la meilleure
    uvt=tous.reshape(-1,2); tt=np.arange(len(uvt)).reshape(-1,3)
    print("  decalage en pixels -> part a cheval", [(d,round(float(np.mean([V.ecart(A,uvt,tt,dx*d/S,dy*d/S).mean() for dx,dy in((1,0),(-1,0),(0,1),(0,-1))])),4)) for d in (0,2,4,8,16,40,120)])
    c=faux.mean(1)*S; H,_,_=np.histogram2d(c[:,1],c[:,0],bins=16,range=[[0,S],[0,S]]); L=np.argsort(H.ravel())[::-1][:4]; print("  cases",[(int(i//16),int(i%16),int(H.ravel()[i])) for i in L]); W=Image.new("RGB",(1240,1240))
    for q,i in enumerate(L):
        y,x=(i//16)*S//16,(i%16)*S//16; im=Image.fromarray(A[y:y+S//16,x:x+S//16]).resize((616,616),0); dr=ImageDraw.Draw(im); z=616/(S/16)
        for e,col in ((tous,(0,120,255)),(faux,(255,0,0))):
            m=((e*S).mean(1)>=(x,y)).all(1)&((e*S).mean(1)<(x+S//16,y+S//16)).all(1)
            for t in e[m]*S: dr.polygon([((p[0]-x)*z,(p[1]-y)*z) for p in t],outline=col)
        W.paste(im,((q%2)*624,(q//2)*624))
    W.save("images/accord_%s.png"%mat)
