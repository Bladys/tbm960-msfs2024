import sys,glob,os
from PIL import Image, ImageDraw
R=sys.argv[1]; out=sys.argv[2]; mn=int(sys.argv[3]); L=[]
for f in glob.glob(R+"/webfetch-*.*"):
    if f.lower().endswith((".jpg",".jpeg",".png",".webp")):
        try: s=Image.open(f).size
        except Exception: continue
        if max(s)>=mn: L.append((f,s))
L.sort(key=lambda a: os.path.basename(a[0])); print(len(L)); c=8; w=246; n=48
for k in range(0,len(L),n):
    P=[]
    for f,s in L[k:k+n]:
        im=Image.open(f); im.draft("RGB",(w*2,w*2)); im=im.convert("RGB"); im.thumbnail((w,164)); q=Image.new("RGB",(w,164)); q.paste(im,(0,0)); d=ImageDraw.Draw(q); t=os.path.basename(f).rsplit("-",1)[1].split(".")[0]; d.rectangle((0,0,44,12),fill=(0,0,0)); d.text((2,1),t,fill=(255,255,0)); P.append(q)
    I=Image.new("RGB",(c*(w+2),((len(P)+c-1)//c)*166),(90,0,90))
    for i,q in enumerate(P): I.paste(q,((i%c)*(w+2),(i//c)*166))
    I.save("%s_%d.jpg"%(out,k//n),quality=87); print("%s_%d.jpg"%(out,k//n),I.size)
