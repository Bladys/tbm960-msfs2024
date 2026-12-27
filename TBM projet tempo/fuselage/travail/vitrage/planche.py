"""planche.py sortie colonnes image... : assemble des rendus"""
import sys; from PIL import Image
V="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/vitrage/vues/"; s,n=sys.argv[1],int(sys.argv[2]); I=[Image.open(V+f).convert("RGB") for f in sys.argv[3:]]
w=max(i.width for i in I); h=max(i.height for i in I); o=Image.new("RGB",(w*n+4*(n-1),(h+4)*((len(I)+n-1)//n)))
for k,i in enumerate(I): o.paste(i,((k%n)*(w+4),(k//n)*(h+4)))
o.save(V+s,quality=90); print(o.size)
