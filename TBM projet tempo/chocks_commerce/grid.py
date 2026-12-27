# crop + enlarge + brighten with pixel grid labelled in full-size photo coordinates
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
src,x0,y0,x1,y1,scale,gamma,step,out = sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6]),float(sys.argv[7]),int(sys.argv[8]),sys.argv[9]
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int(im.width*scale),int(im.height*scale)),Image.BICUBIC)
a=(np.asarray(im).astype(float)/255)**(1/gamma)
im=Image.fromarray((a*255).astype('uint8'))
d=ImageDraw.Draw(im)
for x in range((x0//step+1)*step,x1,step):
    X=(x-x0)*scale; d.line([(X,0),(X,im.height)],fill=(0,255,120) if x%(step*5)==0 else (0,130,70),width=1)
    if x%(step*5)==0: d.text((X+2,2),str(x),fill=(255,255,0))
for y in range((y0//step+1)*step,y1,step):
    Y=(y-y0)*scale; d.line([(0,Y),(im.width,Y)],fill=(0,255,120) if y%(step*5)==0 else (0,130,70),width=1)
    if y%(step*5)==0: d.text((2,Y+1),str(y),fill=(255,255,0))
im.save(out); print(im.size)
