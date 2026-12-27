# agrandissement gradue d'un morceau de photo : loupe.py <photo> x0 y0 x1 y1 zoom gamma sortie [echelle des graduations]
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
f_,x0,y0,x1,y1,e,g,s=sys.argv[1:9]; k=float(sys.argv[9]) if len(sys.argv)>9 else 1.; b=[int(float(v)) for v in (x0,y0,x1,y1)]; e=float(e); g=float(g)
im=Image.open(f_).convert("RGB"); c=np.asarray(im.crop(b).resize((int((b[2]-b[0])*e),int((b[3]-b[1])*e)),Image.LANCZOS)).astype(float)/255; J=Image.fromarray(((c**g)*255).astype(np.uint8)); d=ImageDraw.Draw(J); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13); pas=max(1,round(60/e/10)*10) if e<6 else 5 if e>=10 else 10
for u in range((b[0]//pas+1)*pas,b[2],pas): X=(u-b[0])*e; d.line((X,0,X,J.height),fill=(0,255,255) if (u//pas)%5==0 else (0,110,110)); d.text((X+2,2),"%g"%(u*k),fill=(255,255,0),font=f)
for v in range((b[1]//pas+1)*pas,b[3],pas): Y=(v-b[1])*e; d.line((0,Y,J.width,Y),fill=(0,255,255) if (v//pas)%5==0 else (0,110,110)); d.text((2,Y+1),"%g"%(v*k),fill=(255,255,0),font=f)
J.save(s,quality=93); print(s,J.size)
