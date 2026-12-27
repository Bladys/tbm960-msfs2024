import sys; from PIL import Image
p=sys.argv[1]; L=sys.argv[2].split(","); a=[Image.open("%s_%s.png"%(p,n)).convert("RGB") for n in L]; w,h=a[0].size; c=min(2,len(a)); o=Image.new("RGB",(w*c,h*((len(a)+c-1)//c)))
for i,x in enumerate(a): o.paste(x,((i%c)*w,(i//c)*h))
o.save(p+"_planche.png")
