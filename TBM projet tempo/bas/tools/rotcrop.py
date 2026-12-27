import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
# args: file, out, cx, cy (wheel centre), axis angle deg (lower end toward +x positive), mm/px, zoom px per mm, x range mm, up range mm, gamma
src,out,cx,cy,ang,mmpx,z,xa,xb,ua,ub,gam=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:13])
im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)
W=int((xb-xa)*z); H=int((ub-ua)*z)
X,Y=np.meshgrid((np.arange(W)+.5)/z+xa, ub-(np.arange(H)+.5)/z)
t=np.radians(ang)
px=cx+( X*np.cos(t)-Y*np.sin(t))/mmpx
py=cy+(-X*np.sin(t)-Y*np.cos(t))/mmpx
x0=np.clip(np.floor(px).astype(int),0,a.shape[1]-2); y0=np.clip(np.floor(py).astype(int),0,a.shape[0]-2)
fx=(px-x0)[...,None]; fy=(py-y0)[...,None]
v=a[y0,x0]*(1-fx)*(1-fy)+a[y0,x0+1]*fx*(1-fy)+a[y0+1,x0]*(1-fx)*fy+a[y0+1,x0+1]*fx*fy
v=255*(np.clip(v,0,255)/255)**(1/gam)
o=Image.fromarray(v.astype('uint8')); d=ImageDraw.Draw(o)
for m in range(int(np.ceil(xa/10)*10),int(xb)+1,10):
    x=(m-xa)*z; L=14 if m%50 else 28
    d.line([(x,0),(x,L)],fill=(255,0,255)); d.line([(x,H-1),(x,H-1-L)],fill=(255,0,255))
    if m%50==0: d.text((x+2,L-10),str(m),fill=(255,0,0)); d.line([(x,0),(x,H)],fill=(255,0,255,80))
for m in range(int(np.ceil(ua/10)*10),int(ub)+1,10):
    y=(ub-m)*z; L=14 if m%50 else 28
    d.line([(0,y),(L,y)],fill=(0,160,255)); d.line([(W-1,y),(W-1-L,y)],fill=(0,160,255))
    if m%50==0: d.text((L+2,y-6),str(m),fill=(0,0,255))
o.save(out,quality=95); print(o.size)
