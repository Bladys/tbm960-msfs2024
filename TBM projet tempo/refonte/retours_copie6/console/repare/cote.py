import sys; from PIL import Image,ImageDraw,ImageFont
s=sys.argv[1]; L=sys.argv[2:]; I=[Image.open(x).convert("RGB") for x in L]; h=min(i.height for i in I); I=[i.resize((i.width*h//i.height,h),3) for i in I]; W=Image.new("RGB",(sum(i.width for i in I)+8*(len(I)-1),h)); x=0
for i in I: W.paste(i,(x,0)); x+=i.width+8
W.save(s,quality=92)
