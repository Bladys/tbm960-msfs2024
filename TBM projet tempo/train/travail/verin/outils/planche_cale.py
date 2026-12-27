# planche photo | contour du rendu sur la photo | rendu, pour mes cameras calees. planche_cale.py <dossier> <vue> <sortie> [x0,y0,x1,y1 en px de la photo] [zoom] [mode]
import sys, json
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import map_coordinates
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; d,v,s=sys.argv[1:4]; b=[float(x) for x in sys.argv[4].split(",")] if len(sys.argv)>4 and sys.argv[4]!="-" else None; z=float(sys.argv[5]) if len(sys.argv)>5 else 1.0; mode=sys.argv[6] if len(sys.argv)>6 else "trois"
r=np.asarray(Image.open(d+"/c_%s.png"%v).convert("RGB"),float)
if v=="hl": ph=Image.open(W+"/ngcomp/crops/hl_full.png").convert("RGB"); f,k1,cx,cy=1,0,0,0
else:
    J=json.load(open(W+"/train/travail/verin/faisceau_att3.json")); f,k1=J["f"],J["k1"]; i=int(v[2])-1; o=((i%2)*950,(i//2)*712); ph=Image.open(W+"/bas/mount_%s.jpg"%v[:2]).convert("RGB").crop((o[0],o[1],o[0]+950,o[1]+712)); cx,cy=475,356
    if v[:2]=="lh": ph=ph.transpose(Image.FLIP_LEFT_RIGHT)
b=b or [0,0,ph.width,ph.height]; w,h=int((b[2]-b[0])*z),int((b[3]-b[1])*z); u,t=np.meshgrid(b[0]+(np.arange(w)+.5)/z,b[1]+(np.arange(h)+.5)/z)
if k1:
    xd,yd=(u-cx)/f,(t-cy)/f; rd=np.hypot(xd,yd); q=rd.copy()
    for _ in range(8): q=q-(q*(1+k1*q*q)-rd)/(1+3*k1*q*q)
    g=np.where(rd>1e-9,q/np.maximum(rd,1e-9),1); u2,t2=f*xd*g+cx,f*yd*g+cy
else: u2,t2=u,t
e=r.shape[1]/ph.width; R=np.stack([map_coordinates(r[...,c],[t2*e-.5,u2*e-.5],order=1,mode="nearest") for c in range(3)],-1); R=Image.fromarray(np.clip(R,0,255).astype(np.uint8)); P=ph.resize((w,h),Image.LANCZOS,box=tuple(b))
E=R.convert("L").filter(ImageFilter.GaussianBlur(.6)).filter(ImageFilter.FIND_EDGES).point(lambda x:255 if x>16 else 0); T=P.copy(); T.paste((0,255,60),mask=E)
L=dict(trois=[P,T,R],deux=[P,R],melange=[Image.blend(P,R,.5)],contour=[T],pile=[P,T,R])[mode]
if mode=="pile": im=Image.new("RGB",(w,h*3+16)); [im.paste(q,(0,k*(h+8))) for k,q in enumerate(L)]
else: im=Image.new("RGB",(w*len(L)+8*(len(L)-1),h)); [im.paste(q,(k*(w+8),0)) for k,q in enumerate(L)]
im.save(s,quality=92); print(s,im.size)
