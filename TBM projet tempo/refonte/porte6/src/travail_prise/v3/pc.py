import sys; from PIL import Image, ImageDraw; import numpy as np
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/"
L=[]
for k in sys.argv[3:]:
    i=Image.open(D+k+".png").convert("RGB"); a=np.asarray(i).astype(int); n=((a[...,0]>200)&(a[...,1]<60)&(a[...,2]<60)).sum(); print(k,i.size,"rouge px",n); h=int(sys.argv[2]); i=i.resize((int(i.size[0]*h/i.size[1]),h),Image.LANCZOS); ImageDraw.Draw(i).text((5,5),k,fill=(255,255,0)); L.append(i)
n=3; R=[L[i:i+n] for i in range(0,len(L),n)]; W=max(sum(i.size[0]+4 for i in r) for r in R); A=Image.new("RGB",(W,len(R)*(h+4)),"white")
for y,r in enumerate(R):
    x=0
    for i in r: A.paste(i,(x,y*(h+4))); x+=i.size[0]+4
A.save(D+"v3/"+sys.argv[1],quality=90)
