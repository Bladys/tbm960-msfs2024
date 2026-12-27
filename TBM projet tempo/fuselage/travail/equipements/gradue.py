# gradue.py photo sortie.png x0 y0 x1 y1 agrandissement pas : morceau de photo gradue en pixels d'origine
import sys; from PIL import Image, ImageDraw, ImageFont, ImageOps; Image.MAX_IMAGE_PIXELS=None
f,s=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); k=float(sys.argv[7]); p=int(sys.argv[8]); c=float(sys.argv[9]) if len(sys.argv)>9 else 0
im=Image.open(f).convert("RGB").crop((x0,y0,x1,y1)); im=ImageOps.autocontrast(im,cutoff=c) if c>=0 else im; im=im.resize((int((x1-x0)*k),int((y1-y0)*k)),Image.BICUBIC); d=ImageDraw.Draw(im,"RGBA"); t=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13)
for x in range((x0//p+1)*p,x1,p): X=(x-x0)*k; g=x%(5*p)==0; d.line((X,0,X,im.height),fill=(255,255,0,150 if g else 60)); d.text((X+2,1),str(x),font=t,fill=(255,255,0,255))
for y in range((y0//p+1)*p,y1,p): Y=(y-y0)*k; g=y%(5*p)==0; d.line((0,Y,im.width,Y),fill=(0,255,255,150 if g else 60)); d.text((2,Y+1),str(y),font=t,fill=(0,255,255,255))
im.save(s); print(s,im.size)
