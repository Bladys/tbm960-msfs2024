import sys; from PIL import Image
a=sys.argv; c=int(a[2]); h=int(a[3]); I=[Image.open(f).convert("RGB") for f in a[4:]]; I=[i.resize((round(i.width*h/i.height),h)) for i in I]; R=[I[k:k+c] for k in range(0,len(I),c)]; W=max(sum(i.width+4 for i in r) for r in R); o=Image.new("RGB",(W,(h+4)*len(R)),(255,255,255))
for y,r in enumerate(R):
    x=0
    for i in r: o.paste(i,(x,y*(h+4))); x+=i.width+4
o.save(a[1])
