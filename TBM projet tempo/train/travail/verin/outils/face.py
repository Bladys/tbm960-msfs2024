# photo et rendu cote a cote, chacun recadre autour d'un point : face.py sortie zoom demi_l demi_h  vue:xp,yp:xr,yr ...   (pixels de la photo ; xr,yr dans le rendu ramene a la photo)
import sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw
SUF="_pl" if "pl" in sys.argv else ""; sys.argv=[a for a in sys.argv if a!="pl"]; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; J=json.load(open(W+"/train/travail/verin/faisceau_att3.json")); s,z,dl,dh=sys.argv[1],*map(float,sys.argv[2:5]); L=[]
for a in sys.argv[5:]:
    v,p,q=a.split(":"); p,q=[tuple(map(float,x.split(","))) for x in (p,q)]
    i=int(v[2])-1; o=((i%2)*950,(i//2)*712); ph=Image.open(W+"/bas/mount_%s.jpg"%v[:2]).convert("RGB").crop((o[0],o[1],o[0]+950,o[1]+712)); r=Image.open("vues/c_%s%s.png"%(v,SUF)).convert("RGB")
    if v[:2]=="lh": ph=ph.transpose(Image.FLIP_LEFT_RIGHT)
    e=r.width/950; t=(int(2*dl*z),int(2*dh*z)); A=ph.resize(t,Image.LANCZOS,box=(p[0]-dl,p[1]-dh,p[0]+dl,p[1]+dh)); B=r.resize(t,Image.LANCZOS,box=((q[0]-dl)*e,(q[1]-dh)*e,(q[0]+dl)*e,(q[1]+dh)*e)); im=Image.new("RGB",(2*t[0]+8,t[1])); im.paste(A,(0,0)); im.paste(B,(t[0]+8,0)); ImageDraw.Draw(im).text((6,6),v,fill=(255,0,0)); L.append(im)
im=Image.new("RGB",(L[0].width,sum(i.height+8 for i in L))); y=0
for i in L: im.paste(i,(0,y)); y+=i.height+8
im.save(s,quality=92); print(s,im.size)
