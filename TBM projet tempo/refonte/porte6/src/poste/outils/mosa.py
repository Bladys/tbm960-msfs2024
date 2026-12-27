# mosa.py sortie.jpg largeur colonnes image[@x0,y0,x1,y1 en fractions] ... : planche rapide pour regarder
import sys
from PIL import Image
L=int(sys.argv[2]); C=int(sys.argv[3]); I=[]
for a in sys.argv[4:]:
    f,_,b=a.partition("@"); i=Image.open(f).convert("RGB")
    if b: q=[float(v) for v in b.split(",")]; w,h=i.size; i=i.crop((int(q[0]*w),int(q[1]*h),int(q[2]*w),int(q[3]*h)))
    I.append(i.resize((L,max(1,int(i.height*L/i.width))),Image.LANCZOS))
R=[I[k:k+C] for k in range(0,len(I),C)]; H=[max(i.height for i in r) for r in R]; P=Image.new("RGB",(L*C,sum(H)),(40,40,40)); y=0
for r,h in zip(R,H):
    for k,i in enumerate(r): P.paste(i,(k*L,y))
    y+=h
P.save(sys.argv[1],quality=88)
