"""grille.py <sortie> <larg> <colonnes> <dossier> nom nom ... : gros plans assembles, avec leur nom"""
import sys
from PIL import Image, ImageDraw
out,w,c,d=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; L=sys.argv[5:]; I=[]
for n in L:
    i=Image.open(d+"/"+n+".png").convert("RGB"); i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS); ImageDraw.Draw(i).text((6,4),n,fill=(255,0,0)); I.append(i)
h=I[0].height; r=(len(I)+c-1)//c; o=Image.new("RGB",(c*(w+6),r*(h+6)),(255,0,255))
for k,i in enumerate(I): o.paste(i,((k%c)*(w+6),(k//c)*(h+6)))
o.save(out); print(out,o.size)
