"""paire.py rendu photo sortie x0 y0 x1 y1 [k] : meme cadre (en px de la photo) dans la photo (haut ou gauche) et dans le rendu"""
import sys
from PIL import Image
r=Image.open(sys.argv[1]).convert("RGB"); p=Image.open(sys.argv[2]).convert("RGB"); b=[float(v) for v in sys.argv[4:8]]; k=float(sys.argv[8]) if len(sys.argv)>8 else 4
if r.size!=p.size: r=r.resize(p.size,Image.LANCZOS) if r.width<p.width else r
s=r.width/p.width; w,h=int((b[2]-b[0])*k),int((b[3]-b[1])*k)
a=p.crop([round(v) for v in b]).resize((w,h),Image.LANCZOS); c=r.crop([round(v*s) for v in b]).resize((w,h),Image.LANCZOS)
W=Image.new("RGB",(2*w+10,h) if w<=h*1.3 else (w,2*h+10),(255,0,255)); W.paste(a,(0,0)); W.paste(c,(w+10,0) if w<=h*1.3 else (0,h+10)); W.save(sys.argv[3],quality=92); print(W.size)
