# planche : photo du gros plan, photo + aretes du rendu, rendu ; usage : planche_gp.py rh|lh sortie [x0,y0,x1,y1]
import sys, numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as nd
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/"; v,s=sys.argv[1:3]; b=[int(q) for q in sys.argv[3].split(",")] if len(sys.argv)>3 else (0,0,950,712)
p=Image.open(W+"ref/gp_%s.png"%v).convert("RGB"); p=ImageOps.mirror(p) if v=="lh" else p; r=Image.open(W+"vues/c_gp_%s.png"%v); import json; J=json.load(open(W+"cale_gp.json"))[v]; e_=r.width/950; w_,h_=r.size; u_,t_=np.meshgrid(((np.arange(w_)+.5)/e_-475)/J["f"],((np.arange(h_)+.5)/e_-356)/J["f"]); rd=np.hypot(u_,t_); q_=rd.copy()
for _ in range(9): q_=q_-(q_*(1+J["k1"]*q_*q_)-rd)/(1+3*J["k1"]*q_*q_)
s_=np.where(rd>1e-9,q_/np.maximum(rd,1e-9),1); m_=[(J["f"]*t_*s_+356)*e_-.5,(J["f"]*u_*s_+475)*e_-.5]; r=Image.fromarray(np.stack([nd.map_coordinates(np.asarray(r)[...,c_].astype(float),m_,order=1,mode="nearest") for c_ in range(np.asarray(r).shape[2])],-1).clip(0,255).astype(np.uint8)); a=np.array(r.convert("L"),float); al=np.array(r)[...,3].astype(float) if r.mode=="RGBA" else np.full(a.shape,255.)
k=r.width/950; P=p.resize(r.size,Image.LANCZOS); g=np.hypot(nd.sobel(nd.gaussian_filter(a,1.2),0),nd.sobel(nd.gaussian_filter(a,1.2),1)); e=g>38; e|=np.hypot(nd.sobel(al,0),nd.sobel(al,1))>200; e=nd.binary_dilation(e&(g>=nd.maximum_filter(g,3)-6),iterations=1); q=np.array(P); q[e]=(0,255,60); c=[int(z*k) for z in b]
f=Image.new("RGB",r.size,(118,120,124)); f.paste(r.convert("RGB"),(0,0),r.split()[3] if r.mode=="RGBA" else None); L=[i.crop(c) for i in (P,Image.fromarray(q),f)]; h=max(i.height for i in L); o=Image.new("RGB",(sum(i.width for i in L)+12,h)); x=0
for i in L: o.paste(i,(x,0)); x+=i.width+6
o.save(W+"vues/"+s,quality=91); print(o.size)
