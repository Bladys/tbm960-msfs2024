# zoome.py <photo> <x0,y0,x1,y1> <echelle> <pas de grille> <sortie> : recadrage quadrille, coordonnees natives
import sys, os
from PIL import Image, ImageDraw
P0="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/images/"; F_={"01":"01_fhahf_vers_avant.jpg","02":"02_fhahf_paroi_droite.jpg","03":"03_fhahf_dossier_ruban.jpg","04":"04_n960mr_vers_avant.jpg","05":"05_n960mr_vers_arriere.jpg","06":"06_n960mr_table_oblique.jpg","07":"07_n960mr_table_face.jpg"}
im=Image.open(P0+F_[sys.argv[1]] if sys.argv[1] in F_ else sys.argv[1]).convert("RGB"); b=[int(v) for v in sys.argv[2].split(",")]; e=float(sys.argv[3]); pas=int(sys.argv[4])
c=im.crop(b).resize((int((b[2]-b[0])*e),int((b[3]-b[1])*e)),Image.LANCZOS); d=ImageDraw.Draw(c)
if pas:
    for x in range((b[0]//pas+1)*pas,b[2],pas): d.line([((x-b[0])*e,0),((x-b[0])*e,c.height)],fill=(255,0,0),width=1); d.text(((x-b[0])*e+2,2),str(x),fill=(255,0,0))
    for y in range((b[1]//pas+1)*pas,b[3],pas): d.line([(0,(y-b[1])*e),(c.width,(y-b[1])*e)],fill=(0,0,255),width=1); d.text((2,(y-b[1])*e+2),str(y),fill=(0,0,255))
c.save(sys.argv[5],quality=92); print(sys.argv[5],c.size)
