import sys, io, contextlib, math
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import numpy as np, cotes_aile as G
from PIL import Image, ImageDraw
E=sys.argv[2]; J=__import__("json").load(open(E+"/photos_saumon.json",encoding="utf-8"))["cameras"]
def cam_(c):
    R,P,f,W,H=np.array(c["R"]),np.array(c["pos"]),c["f"],c["w"],c["h"]
    def g(X): q=(X-P)@R.T; return np.stack([W/2+f*q[...,0]/q[...,2], H/2+f*q[...,1]/q[...,2]],-1), f/q[...,2]
    return g
for c in ("hegm","hahf651","n960dh","n2pd"):
    if c in J: P=np.array(J[c]["pos"]); d=np.array([244,3.3,-168.])-P; d/=np.linalg.norm(d); print(c,"position",P.round(0).tolist(),"visee du coude",d.round(3).tolist())
print("LIMITE_SAUMON",np.round(np.asarray(G.LIMITE_SAUMON,float),2).tolist()[:40])
q=np.arange(232,250.01,.1); 
for photo,cle,cadre,zoom,sortie in ((sys.argv[3],"hegm",(3300,2420,1000,560),1.6,sys.argv[5]+"/cb_hegm.png"),(sys.argv[4],"hahf651",(2860,1200,240,110),7.0,sys.argv[5]+"/cb_hahf.png")):
    g=cam_(J[cle]); x0,y0,w,h=cadre; im=Image.open(photo).convert("RGB").crop((x0,y0,x0+w,y0+h)).resize((int(w*zoom),int(h*zoom)),Image.LANCZOS)
    if cle=="hegm": im=im.point(lambda v:min(255,int(v*1.6)))
    d=ImageDraw.Draw(im); u,_=g(brut(q,np.ones(len(q)))); d.line([tuple((p-[x0,y0])*zoom) for p in u],fill=(255,0,255),width=1)
    for qq in range(234,250):
        p,_=g(brut(np.array([float(qq)]),np.array([1.0]))); p=(p[0]-[x0,y0])*zoom; d.ellipse([p[0]-3,p[1]-3,p[0]+3,p[1]+3],outline=(255,255,0)); d.text((p[0]+4,p[1]-12),str(qq),fill=(255,255,0))
    im.save(sortie)
