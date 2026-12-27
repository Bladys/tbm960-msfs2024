# gros.py sortie.jpg vue:x0,y0,x1,y1:gamma ... : tres gros plan photo puis rendu, contraste etale
import sys, json, numpy as np
from PIL import Image, ImageFilter
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; B=T+"travail/bas/"; V=json.load(open(B+"vues_bas.json")); L=[]
for q in sys.argv[2:]:
    v,c,g=q.split(":"); c=[float(x) for x in c.split(",")]; g=float(g); im=Image.open(T+V[v]["fichier"]).convert("RGB"); r=Image.open(B+"vues/r_%s.png"%v).convert("RGB").resize(im.size, Image.LANCZOS)
    b=[int(c[0]*im.width),int(c[1]*im.height),int(c[2]*im.width),int(c[3]*im.height)]; D=[]
    for z,gg in ((im,g),(r,1.0)):
        a=z.crop(b); k=min(1000/a.width,1100/a.height); a=a.resize((int(a.width*k),int(a.height*k)),Image.BICUBIC); x=(np.asarray(a,float)/255)**gg; lo,hi=np.percentile(x,2),np.percentile(x,98); x=np.clip((x-lo)/(hi-lo),0,1); D.append(Image.fromarray((x*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(5,50,2)))
    w=Image.new("RGB",(D[0].width*2+10,D[0].height),"white"); w.paste(D[0],(0,0)); w.paste(D[1],(D[0].width+10,0)); L.append(w)
o=Image.new("RGB",(max(i.width for i in L),sum(i.height for i in L)+10*(len(L)-1)),"white"); y=0
for i in L: o.paste(i,(0,y)); y+=i.height+10
o.save(B+"vues/"+sys.argv[1],quality=92); print(o.size)
