"""planche.py sortie.jpg "Titre" "etat" colonnes "image|legende" ... : planche a envoyer, cases 16:10, legendes en francais"""
import sys
from PIL import Image,ImageDraw,ImageFont
o,ti,et,c=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]); E=[a.split('|') for a in sys.argv[5:]]
W,H,G,B,T=1000,625,14,46,96; F=lambda s,b=False: ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),s)
n=(len(E)+c-1)//c; S=Image.new('RGB',(c*W+(c+1)*G,T+n*(H+B+G)+G),(24,26,30)); d=ImageDraw.Draw(S)
d.text((G+4,14),ti,font=F(46,True),fill=(240,240,240)); x=G+4+d.textlength(ti,font=F(46,True))+28; d.text((x,32),et,font=F(27),fill=(170,178,190))
for i,(p,l) in enumerate(E):
    a=Image.open(p).convert('RGB'); k=max(W/a.width,H/a.height)
    if a.width/a.height<1.15: k=min(W/a.width,H/a.height)
    a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS); m=Image.new('RGB',(W,H),(36,38,43)); m.paste(a,((W-a.width)//2,(H-a.height)//2))
    X=G+(i%c)*(W+G); Y=T+(i//c)*(H+B+G); S.paste(m,(X,Y)); d.text((X+4,Y+H+4),l,font=F(27),fill=(225,228,233))
S.save(o,quality=90); print(o,S.size)
