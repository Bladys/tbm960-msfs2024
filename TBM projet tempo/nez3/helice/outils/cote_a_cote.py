# python cote_a_cote.py <sortie.png> <largeur de chaque> nom1 [nom2 ...] [-suffixes ph,av,nv]
import sys
from PIL import Image
import os; D=os.environ.get("DV","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/vues/ph")+"/"
a=sys.argv[1:]; suf="ph,nv".split(",")
if "-s" in a: i=a.index("-s"); suf=a[i+1].split(","); a=a[:i]+a[i+2:]
out,l=a[0],int(a[1]); lignes=[]
for n in a[2:]:
    ims=[Image.open(D+"%s_%s.png"%(n,s)).convert("RGB") for s in suf]; ims=[i.resize((l,round(i.height*l/i.width)),Image.LANCZOS) for i in ims]
    o=Image.new("RGB",(sum(i.width for i in ims)+8*(len(ims)-1),ims[0].height),(255,0,255)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+8
    lignes.append(o)
o=Image.new("RGB",(max(i.width for i in lignes),sum(i.height+8 for i in lignes)-8),(255,0,255)); y=0
for i in lignes: o.paste(i,(0,y)); y+=i.height+8
o.save(out); print(o.size)
