"""mosaique.py <dossier> <sortie.jpg> <colonnes> <largeur> nom nom ... : images cote a cote avec leur nom"""
import sys; from PIL import Image, ImageDraw
D,S,c,W=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); I=[Image.open("%s/%s.png"%(D,n)).convert("RGB") for n in sys.argv[5:]]; I=[i.resize((W,round(i.height*W/i.width)),Image.LANCZOS) for i in I]; h=max(i.height for i in I); o=Image.new("RGB",(W*c,h*((len(I)+c-1)//c)))
for k,(i,n) in enumerate(zip(I,sys.argv[5:])): o.paste(i,(k%c*W,k//c*h)); ImageDraw.Draw(o).text((k%c*W+8,k//c*h+6),n,fill=(255,40,40))
o.save(D+"/"+S,quality=92)
