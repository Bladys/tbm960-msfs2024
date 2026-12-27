import numpy as np, json, sys
from PIL import Image, ImageDraw
T="H:/TBM 980/TBM 960/TBM projet tempo/"; z="coque"
d=np.load(T+"refonte/porte6/src/poste/%s/avant.npz"%z); I=json.loads(str(d["info"])); H=2048; M=Image.new("RGB",(H,H),(30,30,30)); DM=ImageDraw.Draw(M); occ=Image.new("L",(H,H)); DO=ImageDraw.Draw(occ)
for k,o in enumerate(I):
    if o["type"]!="MESH": continue
    co,vi,uv,ls,lt,mi,f=(d["%d_%s"%(k,s)] for s in("co","vi","uv","ls","lt","mi","f")); fin=json.loads(o["fin"]) if o["fin"] else []; A={}
    for a,b,m,q in zip(ls,lt,mi,f):
        n=o["mats"][m]
        if not n.startswith("CKP_COQUE"): continue
        P=(uv[a:a+b]*[1,-1]+[0,1])*H; lab=fin[q][0]; c=dict(coque_moquette=(60,200,60),coque_noir_mat=(200,60,200),coque_creme=(210,210,200),coque_bas=(110,140,170),coque_casquette=(90,90,90),coque_ciel=(200,220,240),coque_provisoire=(0,0,255)).get(lab,(255,200,0))
        if o["nom"]=="COQ_CLOISON": c=(0,255,255)
        Pl=[tuple(x) for x in P.tolist()]; DM.polygon(Pl,fill=c); DO.polygon(Pl,fill=255)
        X=co[vi[a:a+b]]; ar=np.linalg.norm(sum(np.cross(X[i]-X[0],X[i+1]-X[0]) for i in range(1,b-1)))/2*1e6; p=uv[a:a+b]*4096; au=abs(sum((p[i]-p[0])[0]*(p[i+1]-p[0])[1]-(p[i]-p[0])[1]*(p[i+1]-p[0])[0] for i in range(1,b-1)))/2; e=A.setdefault((n,lab),[0,0,0]); e[0]+=ar; e[1]+=au; e[2]+=1
    for q,(a,b,c) in A.items(): print(o["nom"],*q,"%.3f m2  %.2f px/mm  %d faces"%(a/1e6,(b/a)**.5,c))
print("occupation",np.asarray(occ).mean()/255); M.resize((1024,1024),Image.BOX).save(T+"refonte/porte6/img/poste/travail/atlas_coque.png")
