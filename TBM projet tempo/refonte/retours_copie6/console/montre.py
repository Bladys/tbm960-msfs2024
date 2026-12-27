import sys; from PIL import Image
S=sys.argv[1]; H=int(sys.argv[2]); L=[]
for a in sys.argv[3:]:
    f,*c=a.split("@"); im=Image.open(f).convert("RGB")
    if c: x=list(map(float,c[0].split(","))); w,h=im.size; im=im.crop(tuple(int(q) for q in (x if max(x)>1 else (x[0]*w,x[1]*h,x[2]*w,x[3]*h))))
    L.append(im.resize((max(1,im.width*H//im.height),H),3)); print(f,im.size)
T=Image.new("RGB",(sum(i.width for i in L)+6*len(L),H)); x=0
for i in L: T.paste(i,(x,0)); x+=i.width+6
T.save(S)
