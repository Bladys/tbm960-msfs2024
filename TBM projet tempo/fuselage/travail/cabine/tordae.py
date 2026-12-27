# tordae.py rendu.png sortie.jpg [photo|duo|contour] : distorsion de la photo ae appliquee au rendu, puis planche photo | rendu
import sys, json, numpy as np
from PIL import Image, ImageFilter
import calae as K
p=json.load(open(sys.argv[4] if len(sys.argv)>4 else "cam_ae.json")); a=Image.open(sys.argv[1]).convert("RGB"); k=a.width/760; W,H=640*3//2,853*3//2; s=1.5
u,v=np.meshgrid((np.arange(W)+.5)/s-320,(np.arange(H)+.5)/s-426.5); x,y=u.copy(),v.copy()
for _ in range(25): q=1+p[7]*(x*x+y*y)/426.5**2; x,y=u/q,v/q
A=np.asarray(a); X=np.clip(((x+380)*k).astype(int),0,A.shape[1]-1); Y=np.clip(((y+490)*k).astype(int),0,A.shape[0]-1); r=Image.fromarray(A[Y,X]); ph=Image.open("ref/aero6834.png").convert("RGB").resize((W,H),Image.LANCZOS)
m=sys.argv[3] if len(sys.argv)>3 else "duo"
if m=="contour":
    e=np.asarray(r.convert("L").filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES),float); B=np.asarray(ph).copy(); B[e>22]=[255,40,0]; Image.fromarray(B).save(sys.argv[2],quality=90)
else: o=Image.new("RGB",(W*2+8,H)); o.paste(ph,(0,0)); o.paste(r,(W+8,0)); o.save(sys.argv[2],quality=90)
print(sys.argv[2])
