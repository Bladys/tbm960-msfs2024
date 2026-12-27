# met cote a cote la photo (meme cadre) et un ou plusieurs rendus : cote2.py photo x,y,w,h sortie.jpg gamma rendu1 [rendu2...]
from commun import *
ph=sys.argv[1]; b=[float(v) for v in sys.argv[2].split(",")]; g=float(sys.argv[4]); R=[Image.open(f).convert("RGB") for f in sys.argv[5:]]; w,h=R[0].size; c=crop(ph,b,w,g).resize((w,h)); L=[c]+R; o=Image.new("RGB",((w+8)*len(L)-8,h),(255,0,255))
for i,m in enumerate(L): o.paste(m,(i*(w+8),0))
if o.width>2400: o=o.resize((2400,int(o.height*2400/o.width)),Image.LANCZOS)
o.save(sys.argv[3],quality=91); print(sys.argv[3],o.size)
