# paire photo / modele agrandie : paire.py vue x0,y0,x1,y1 zoom sortie [modele.png]
import json, sys
from PIL import Image
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; O=W+"fus3/porte_cabine/"
V=json.load(open(O+"src/photos_fus.json",encoding="utf-8"))["vues"]; vue, b, z, f = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], float(sys.argv[3]), sys.argv[4]; cote = "cote" in sys.argv
v=V[vue]; ph=Image.open(W+"fuselage/pointage/photos/"+v["photo"]+".jpg").convert("RGB"); x0,y0,w,h=v["x0"],v["y0"],v["w"],v["h"]; p=ph.crop((int(x0+b[0]*w),int(y0+b[1]*h),int(x0+b[2]*w),int(y0+b[3]*h))); m=Image.open(O+"vues/r_%s.png"%vue).convert("RGB"); c=m.crop((int(b[0]*m.width),int(b[1]*m.height),int(b[2]*m.width),int(b[3]*m.height))); s=(int(p.width*z),int(p.height*z)); p=p.resize(s,3); c=c.resize(s,3)
R=Image.new("RGB",(s[0]*2+6,s[1]) if cote else (s[0],2*s[1]+6)); R.paste(p,(0,0)); R.paste(c,(s[0]+6,0) if cote else (0,s[1]+6)); R.save(O+f,quality=91); print(f,R.size)
