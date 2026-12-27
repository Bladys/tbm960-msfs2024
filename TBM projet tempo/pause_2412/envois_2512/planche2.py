import sys
from PIL import Image, ImageDraw, ImageFont
# planche2.py sortie cols largeur  fichier=legende ...
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); A=[a.split("=",1) for a in sys.argv[4:]]; h=int(w*.6); n=(len(A)+c-1)//c
P=Image.new("RGB",(c*w,n*(h+34)),(24,26,30)); d=ImageDraw.Draw(P); f=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",20)
for i,(p,t) in enumerate(A):
    im=Image.open(p).convert("RGB"); im.thumbnail((w-6,h-4)); x,y=(i%c)*w,(i//c)*(h+34); P.paste(im,(x+(w-im.width)//2,y+34+(h-im.height)//2)); d.text((x+8,y+4),t,font=f,fill=(235,235,235))
P.save(o,quality=88)
