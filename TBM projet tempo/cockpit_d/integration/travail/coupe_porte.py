import sys; sys.path[:0]=["outils","../socle"]; import degage as G, numpy as np
from PIL import Image, ImageDraw
V,K,N,M=G.triangles("TBM960_FUSELAGE_LOD0.gltf"); Vc,Kc,Nc,Mc=G.triangles("TBM960_COCKPIT_LOD0.gltf")
C={"PORTE_PILOTE_MESH":(220,40,40),"FUSELAGE_MESH":(240,150,0),"POR_013":(0,110,220),"COCKPIT_COQUE":(0,160,90)}
def seg(V,axe,v):
    s=V[...,axe]-v; R=[]
    for i,j in ((0,1),(1,2),(2,0)):
        m=(s[:,i]*s[:,j])<0; t=s[:,i]/(s[:,i]-s[:,j]+1e-12); R.append((m,V[:,i]+t[:,None]*(V[:,j]-V[:,i])))
    out=[]
    m=np.stack([r[0] for r in R],1); p=np.stack([r[1] for r in R],1); g=m.sum(1)==2
    for k in np.nonzero(g)[0]: out.append(p[k][m[k]])
    return np.array(out) if out else np.zeros((0,2,3))
def dessin(axe,v,u,w,x0,x1,y0,y1,f,ech=70):
    W,H=int((x1-x0)*ech),int((y1-y0)*ech); im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
    for (VV,KK,NN,MM) in ((V,K,N,M),(Vc,Kc,Nc,Mc)):
        for i,(n,m) in enumerate(zip(NN,MM)):
            if n not in C or m in("TBM960_ZONE_DE_CLIC",) or m.startswith("CKP_COLL"): continue
            for s in seg(VV[KK==i],axe,v): d.line([((s[0][u]-x0)*ech,H-(s[0][w]-y0)*ech),((s[1][u]-x0)*ech,H-(s[1][w]-y0)*ech)],fill=C[n],width=2)
    for x in range(int(np.ceil(x0)),int(x1)+1): d.text(((x-x0)*ech,H-12),str(x),fill=(120,120,120)); d.line([((x-x0)*ech,H-16),((x-x0)*ech,H-20)],fill=(120,120,120))
    for y in range(int(np.ceil(y0)),int(y1)+1): d.text((2,H-(y-y0)*ech-5),str(y),fill=(120,120,120))
    d.text((40,4),f,fill=(0,0,0)); return im
A=[dessin(1,24.6,2,0,-146.5,-139.5,17,26,"y=24.6"),dessin(1,25.2,2,0,-146.5,-139.5,17,26,"y=25.2")]
h=max(a.size[1] for a in A); im=Image.new("RGB",(sum(a.size[0] for a in A)+10,h),"white"); x=0
for a in A: im.paste(a,(x,0)); x+=a.size[0]+10
im.save("images/coupe_porte.png"); print(im.size)
