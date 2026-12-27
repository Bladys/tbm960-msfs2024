# colle.py <sortie.png> <nom de vue> <essai>... : met cote a cote les images de canal3.sh, avec leur titre
import sys; from PIL import Image, ImageDraw
D="refonte/retours_copie6/lumiere/vues/"; s,n=sys.argv[1:3]; E=sys.argv[3:]; im=Image.new("RGB",(700*len(E),585),"white"); d=ImageDraw.Draw(im)
for i,k in enumerate(E): im.paste(Image.open(D+"%s_%s_ao.png"%(n,k)).convert("RGB"),(700*i,30)); d.text((700*i+8,8),n+"  "+k,fill="black")
im.save(s)
