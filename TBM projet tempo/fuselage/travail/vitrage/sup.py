"""photo contre rendu : sup.py vue sortie mode [cadre]   (mode : trois melange contour cote)"""
import sys, os
from PIL import Image, ImageFilter
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; v,s,mode=sys.argv[1:4]; z=[float(x) for x in sys.argv[4].split(",")] if len(sys.argv)>4 else None; V=D+"travail/vitrage/vues/"
f=D+"vues_fus/%s.jpg"%v; f=f if os.path.exists(f) else V+"p_%s.jpg"%v; p=Image.open(f).convert("RGB"); r=Image.open(V+"r_%s.png"%v).convert("RGB").resize(p.size)
if z: b=(int(z[0]*p.width),int(z[1]*p.height),int(z[2]*p.width),int(z[3]*p.height)); p,r=p.crop(b),r.crop(b)
k=max(1,min(3,1500//max(1,p.width))) if mode!="trois" else 1
if k>1: p,r=(q.resize((q.width*k,q.height*k),Image.LANCZOS) for q in (p,r))
g=r.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda x:255 if x>22 else 0); t=p.copy(); t.paste((0,255,60),mask=g); L={"trois":[p,t,r],"melange":[Image.blend(p,r,.5)],"contour":[t],"cote":[p,r]}[mode]
im=Image.new("RGB",(sum(x.width for x in L)+8*(len(L)-1),p.height)); x=0
for q in L: im.paste(q,(x,0)); x+=q.width+8
im.save(s,quality=90); print(s,im.size)
