# sur05c.py : contours de DRO_006 sur la photo 05c calee
import sys, json, os, pickle, numpy as np; sys.path.insert(0,".")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("cal05c.py",encoding="utf-8").read().split("S=[]")[0])
p=np.array(json.load(open("cal05c.json"))[0]); SC=pickle.load(open("scene.pkl","rb"))
from PIL import Image, ImageDraw
a=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/05c_bas_droit_prise_statique.png").convert("RGB"); a=Image.fromarray((np.clip((np.asarray(a).astype(float)/255),0,1)**.7*255).astype(np.uint8))
x0,y0,x1,y1=690,280,850,390; z=9.0; c=a.crop((x0,y0,x1,y1)).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS); nu=c.copy(); d=ImageDraw.Draw(c); cam=p[:3]
for n,ou,V,T in SC:
    if ou!="HAUT" or not n.startswith(("DRO_006","DRO_007","PLQ_VOLANT_D")): continue
    V=np.asarray(V,float); q=(proj(p,V)-(x0,y0))*z; T=np.asarray(T); N=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); L=np.linalg.norm(N,axis=1); ok=L>1e-12; T,N=T[ok],N[ok]/L[ok][:,None]
    face=((cam-V[T[:,0]])*N).sum(1)>0; E={}
    key=np.round(V*2000).astype(int); ids={}; id_=np.array([ids.setdefault(tuple(k),len(ids)) for k in key])
    for i,t in enumerate(T):
        for u,v in ((0,1),(1,2),(2,0)): E.setdefault((min(id_[t[u]],id_[t[v]]),max(id_[t[u]],id_[t[v]])),[]).append((i,t[u],t[v]))
    for k,L_ in E.items():
        f=[face[i] for i,_,_ in L_]
        if len(L_)==1 or any(f)!=all(f) : i,u,v=L_[0]; d.line([tuple(q[u]),tuple(q[v])],fill=(0,255,90) if n.startswith("DRO_006") and "FIXE" not in n else (255,200,0),width=2)
W=Image.new("RGB",(c.size[0]*2+8,c.size[1])); W.paste(nu,(0,0)); W.paste(c,(c.size[0]+8,0)); W.save("rendus/z_s05c.png"); print(W.size)
