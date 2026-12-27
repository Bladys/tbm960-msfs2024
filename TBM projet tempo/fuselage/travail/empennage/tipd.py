# tipd.py vue:dx,dy[,rot,echelle] ... : contours du rendu decales (px) sur la photo, agrandis 2x -> ref/q4.jpg
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, affine_transform
L=[]
for s in sys.argv[1:]:
    v,b=s.split(":"); b=[float(q) for q in b.split(",")]+[0,1][max(0,len(b.split(","))-2):]; p=Image.open("ref/p_%s.jpg"%v).convert("RGB"); r=Image.open("vues/r_%s.png"%v).convert("RGB").resize(p.size,Image.LANCZOS); g=np.asarray(r).astype(float).mean(-1); g=gaussian_filter(g,.8); e=np.hypot(*np.gradient(g)); m=(e>max(4,np.percentile(e,95))).astype(float); H,W=m.shape; k=2
    t=np.radians(b[2]); A=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])/b[3]/k; c=np.array([H/2,W/2]); d=np.array([b[1],b[0]]); M=affine_transform(m,A,offset=c-A@((c+d)*k),output_shape=(H*k,W*k),order=1); q=np.asarray(p.resize((W*k,H*k),Image.BICUBIC)).copy(); z=M>.5; q[z]=(.3*q[z]+.7*np.array([0,255,60])).astype(np.uint8); L.append(Image.fromarray(q))
o=Image.new("RGB",(2000,sum(a.height+5 for a in L))); y=0
for a in L: o.paste(a,(0,y)); y+=a.height+5
o.save("ref/q4.jpg",quality=90); print(o.size)
