"""python crops.py sortie.jpg video x0:y0:x1:y1 (pixels de la vraie image) dossier [zoom]"""
import sys
from PIL import Image
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; out,v,b,dos=sys.argv[1:5]; H=int(sys.argv[5]) if len(sys.argv)>5 else 700
u=Image.open(D+"outils/video_moteur/v%s.png"%v).convert("RGB"); r=Image.open(D+"barre_capot/images/%s/r_v%s.png"%(dos,v)).convert("RGB"); k=r.width/u.width; b=[int(x) for x in b.split(":")]
A=u.crop(b); B=r.crop([int(x*k) for x in b]); A=A.resize((A.width*H//A.height,H),Image.LANCZOS); B=B.resize((A.width,H),Image.LANCZOS); S=Image.new("RGB",(A.width*2+10,H),"white"); S.paste(A,(0,0)); S.paste(B,(A.width+10,0)); S.save(D+"barre_capot/images/ref/"+out,quality=92); print(S.size)
