import sys
from PIL import Image
# duo.py <cote_x.jpg> <sortie> x0 y0 x1 y1 (pixels dans la moitie 1300x1014) [largeur de chaque moitie]
e,s=sys.argv[1:3]; x0,y0,x1,y1=[int(v) for v in sys.argv[3:7]]; m=int(sys.argv[7]) if len(sys.argv)>7 else 950
im=Image.open(e).convert("RGB"); W,H=im.size; d=W-1300
a=im.crop((x0,y0,x1,y1)); b=im.crop((d+x0,y0,d+x1,y1)); r=m/(x1-x0); q=lambda i:i.resize((m,int(i.size[1]*r)),Image.LANCZOS); a,b=q(a),q(b)
vert=len(sys.argv)>8
if vert: o=Image.new("RGB",(m,a.size[1]*2+8),(255,0,255)); o.paste(a,(0,0)); o.paste(b,(0,a.size[1]+8))
else: o=Image.new("RGB",(m*2+8,a.size[1]),(255,0,255)); o.paste(a,(0,0)); o.paste(b,(m+8,0))
o.save(s); print(o.size)
