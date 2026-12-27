# iso-q et iso-v de la peau du bout d'aile sur la photo N2PD, pour une camera donnee : iso.py FD etude camera.json sortie
import sys, io, contextlib
src=open(sys.argv[2]+"/pose6.py",encoding="utf-8").read(); src=src[:src.index("def ajuste(")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
from PIL import Image, ImageDraw
J=json.load(open(sys.argv[2]+"/"+sys.argv[3])); c=np.array(J["c"]); im=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n2pd_930_left_lamp_bay_1920.jpg").convert("RGB"); x0,y0,x1,y1=180,380,1900,900; im=im.crop((x0,y0,x1,y1)); d=ImageDraw.Draw(im); C=c[3:6]
def ligne(q,v,col,w=1):
    P=pt(q,v); N=nm(q,v); vis=((C-P)*N).sum(1)>0; I=proj(c,P,WN)-[x0,y0]
    for i in range(len(I)-1):
        if vis[i] and vis[i+1]: d.line([tuple(I[i]),tuple(I[i+1])],fill=col,width=w)
v=np.linspace(-14,14,281)
for q in np.arange(231,254,1.0): ligne(np.full(281,q),v,(255,60,60) if abs(q%5)<.01 else (170,60,160))
ligne(np.full(281,230.73),v,(0,255,0),2); qv=np.linspace(228,262,341)
for k in range(-12,13): ligne(qv,np.full(341,float(k)),(255,220,0) if k==0 else ((60,160,255) if k<0 else (0,220,220)))
for P in (Fm,): I=proj(c,PT(P),WN)-[x0,y0]; d.line([tuple(p) for p in np.vstack([I,I[:1]])],fill=(255,255,255),width=1)
im.save(sys.argv[4],quality=90)
