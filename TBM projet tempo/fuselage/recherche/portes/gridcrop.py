# gridcrop.py src out x0 y0 x1 y1 zoom step : enlarged crop with a pixel ruler of the original image
import sys
from PIL import Image, ImageDraw, ImageFont
s,o=sys.argv[1:3]; x0,y0,x1,y1=[int(float(v)) for v in sys.argv[3:7]]; z=float(sys.argv[7]); st=int(sys.argv[8])
im=Image.open(s).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS); g=ImageDraw.Draw(im,'RGBA'); f=ImageFont.truetype("arial.ttf",15)
for x in range((x0//st+1)*st,x1,st):
    X=(x-x0)*z; b=x%(5*st)==0; g.line([(X,0),(X,im.height)],fill=(255,0,0,110 if b else 45)); 
    if b or z*st>45: g.text((X+2,1),str(x),fill=(255,0,0,255),font=f)
for y in range((y0//st+1)*st,y1,st):
    Y=(y-y0)*z; b=y%(5*st)==0; g.line([(0,Y),(im.width,Y)],fill=(0,0,255,110 if b else 45)); 
    if b or z*st>45: g.text((2,Y+1),str(y),fill=(0,0,255,255),font=f)
im.save(o,quality=93); print(o,im.size)
