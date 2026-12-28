import sys; from PIL import Image; D="refonte/retours_copie8/porte/"; I=[Image.open(D+n+".jpg").convert("RGB") for n in sys.argv[2:]]; w=max(i.width for i in I); W=Image.new("RGB",(w,sum(i.height+6 for i in I))); y=0
for i in I: W.paste(i,(0,y)); y+=i.height+6
W.save("refonte/retours_copie8/rebord/"+sys.argv[1]+".jpg",quality=90); print(W.size)
