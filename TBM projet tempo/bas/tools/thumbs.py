import sys
from PIL import Image,ImageDraw
out=sys.argv[1]; n=int(sys.argv[2]); W=int(sys.argv[3]); L=[]
for p in sys.argv[4:]:
    im=Image.open(p).convert('RGB'); w,h=im.size; s=W/w; t=im.resize((W,int(h*s)),Image.BILINEAR); d=ImageDraw.Draw(t)
    step=200 if w<3000 else 500
    for k in range(0,w,step): d.line((k*s,0,k*s,t.height),fill=(255,0,0) if k%(2*step)==0 else (120,60,60)); d.text((k*s+2,1),str(k),fill=(255,255,0))
    for k in range(0,h,step): d.line((0,k*s,W,k*s),fill=(255,0,0) if k%(2*step)==0 else (120,60,60)); d.text((1,k*s+1),str(k),fill=(255,255,0))
    d.text((60,14),p[-10:-4]+' %dx%d'%(w,h),fill=(0,255,0)); L.append(t)
H=max(t.height for t in L)+4; o=Image.new('RGB',(W*n,H*((len(L)+n-1)//n)))
for k,t in enumerate(L): o.paste(t,((k%n)*W,(k//n)*H))
o.save(out,quality=88); print(o.size)
