# compose photo et rendu : gauche photo, milieu melange, droite rendu (ou bandes alternees). superpose.py <dossier des rendus> <vue> <sortie> [mode] [x0,y0,x1,y1 en fraction]
import sys,json,os
from PIL import Image, ImageChops, ImageFilter
D=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train"; vues=json.load(open(D+"/travail/bas/vues_bas.json")); d,v,s=sys.argv[1:4]; mode=sys.argv[4] if len(sys.argv)>4 else "trois"; z=[float(x) for x in sys.argv[5].split(",")] if len(sys.argv)>5 else None
p=Image.open(D+"/"+vues[v]["fichier"]).convert("RGB"); r=Image.open(d+"/r_%s.png"%v).convert("RGB").resize(p.size)
if z: b=(int(z[0]*p.width),int(z[1]*p.height),int(z[2]*p.width),int(z[3]*p.height)); p,r=p.crop(b),r.crop(b)
g=r.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda x:255 if x>28 else 0); t=p.copy(); t.paste((0,255,60),mask=g)
if mode=="trois": L=[p,t,r]
elif mode=="melange": L=[Image.blend(p,r,.5)]
else: L=[t]
im=Image.new("RGB",(sum(x.width for x in L)+8*(len(L)-1),p.height)); x=0
for q in L: im.paste(q,(x,0)); x+=q.width+8
im.save(s,quality=90); print(s,im.size)
