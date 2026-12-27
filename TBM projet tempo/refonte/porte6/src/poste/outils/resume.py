import numpy as np, json, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T="H:/TBM 980/TBM 960/TBM projet tempo/"
for z in sys.argv[1:]:
    d=np.load(T+"refonte/porte6/src/poste/%s/avant.npz"%z); I=json.loads(str(d["info"])); im=np.asarray(Image.open(T+"cockpit_d/zones/%s/sortie/texture/CKP_%s_ALBD.png"%(z,z.upper())).convert("RGB")); print("##",z,im.shape)
    for k,o in enumerate(I):
        if o["type"]!="MESH": continue
        co,vi,uv,ls,lt,mi,f=(d["%d_%s"%(k,s)] for s in("co","vi","uv","ls","lt","mi","f")); fin=json.loads(o["fin"]) if o["fin"] else []
        print(o["nom"],"v",len(co),"p",len(ls),"tri",int((lt-2).sum()),"par",o["parent"],"boite",np.round(co.min(0),3),np.round(co.max(0),3),o["users"],[a for a in o["attrs"] if not a.startswith(".")][:9])
        c=np.array([uv[a:a+b].mean(0) for a,b in zip(ls,lt)])
        for q in sorted(set(zip(mi.tolist(),f.tolist()))):
            s=(mi==q[0])&(f==q[1]); p=c[s]; h=len(im); col=im[((1-p[:,1])%1*h).astype(int)%h,(p[:,0]%1*h).astype(int)%h].mean(0)
            print("     ",o["mats"][q[0]],fin[q[1]] if q[1]<len(fin) else q[1],int(s.sum()),np.round(col))
