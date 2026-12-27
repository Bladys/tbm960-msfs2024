import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
src,out,x0,y0,x1,y1,z,step=sys.argv[1],sys.argv[2],*[int(v) for v in sys.argv[3:9]]
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.LANCZOS)
im=ImageOps.autocontrast(im,cutoff=1)
d=ImageDraw.Draw(im); f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
for x in range((x0//step+1)*step,x1,step):
    d.line([((x-x0)*z,0),((x-x0)*z,im.size[1])],fill=(0,200,255),width=1); d.text(((x-x0)*z+2,2),str(x),fill=(255,60,60),font=f)
for y in range((y0//step+1)*step,y1,step):
    d.line([(0,(y-y0)*z),(im.size[0],(y-y0)*z)],fill=(0,200,255),width=1); d.text((2,(y-y0)*z+1),str(y),fill=(255,60,60),font=f)
im.save(out); print(im.size)
