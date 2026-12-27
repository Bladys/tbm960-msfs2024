import sys, json, numpy as np; sys.path.insert(0, sys.argv[1]); Q=sys.argv[2]
import surface_fuselage as S
from PIL import Image, ImageDraw
PH=json.load(open(sys.argv[1]+"/photos_fus.json",encoding="utf-8")); T="H:/TBM 980/TBM 960/TBM projet tempo/fuselage/vues_fus/"
def proj(P,c):
    R=np.array(c["R"]); X=(np.asarray(P)-np.array(c["pos"]))@R.T; x,y=X[:,0]/X[:,2],X[:,1]/X[:,2]; r=x*x+y*y; k=1+c["k1"]*r; return np.stack([c["w"]/2+c["f"]*x*k, c["h"]/2+c["f"]*y*k],1)
Y=np.linspace(9.5,25,24); C={}
for a in (-363.6,-365.3,-367.9): C[a]=np.array([S.flanc(np.array([y]),np.array([a]),1)[0] for y in Y]).reshape(-1,3); print(a,C[a][0],C[a][-1])
for v,cote in (("kt_queue",1),("hf_queue",1),("pg_queue",-1),("dh_queue",1)):
    q=PH["vues"][v]; c=PH["cameras"][q["photo"]]; im=Image.open(T+v+".jpg").convert("RGB"); k=im.size[0]/q["w"]; f=lambda P:(proj(P,c)-[q["x0"],q["y0"]])*k
    B=np.array([(x,y,a) for x in (cote*2,cote*8) for y in (8,28) for a in (-380,-345)],float); b=f(B); lo=b.min(0)-10; hi=b.max(0)+10; box=[int(max(0,lo[0])),int(max(0,lo[1])),int(min(im.size[0],hi[0])),int(min(im.size[1],hi[1]))]; z=1000/(box[2]-box[0]); g=im.crop(box).resize((1000,int((box[3]-box[1])*z)),Image.LANCZOS); g2=g.copy(); d=ImageDraw.Draw(g2)
    for a,col in ((-363.6,(255,0,0)),(-365.3,(0,220,0)),(-367.9,(0,120,255))):
        P=C[a]*[cote,1,1]; w=(f(P)-box[:2])*z; d.line([tuple(t) for t in w],fill=col,width=1)
    h=Image.new("RGB",(1000,g.size[1]*2+6),"white"); h.paste(g,(0,0)); h.paste(g2,(0,g.size[1]+6)); h.save(Q+"/travail/joint_%s.png"%v); print(v,im.size,h.size)
