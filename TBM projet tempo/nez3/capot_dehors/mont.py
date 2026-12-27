import sys
from PIL import Image
out=sys.argv[1]; col=int(sys.argv[2]); L=[Image.open("vues/"+n+("" if "." in n else ".png")).convert("RGB") for n in sys.argv[3:]]; w=1000; L=[i.resize((w,int(i.height*w/i.width)),Image.LANCZOS) for i in L]; R=[L[k:k+col] for k in range(0,len(L),col)]; H=[max(i.height for i in r) for r in R]; o=Image.new("RGB",(col*(w+8)-8,sum(H)+8*(len(R)-1)),(255,0,255)); y=0
for r,h in zip(R,H):
    for k,i in enumerate(r): o.paste(i,(k*(w+8),y))
    y+=h+8
o.save("vues/"+out,quality=91); print(o.size)
