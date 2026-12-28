# planche.sh <nom> : quatre angles de la prise de main (p34, n02, siege, fhp) avec la forme precedente g0 a droite
cd "/h/TBM 980/TBM 960/TBM projet tempo"; A=refonte/retours_copie8/porte/apercu_n.py; N=$1
for v in fhp p34 n02 siege; do (NOM=$N timeout 60 venv/Scripts/python.exe -X utf8 -B $A $v 2>&1 | grep -i erreur) & done; wait
venv/Scripts/python.exe - $N <<'P'
import sys
from PIL import Image
N=sys.argv[1]; p="refonte/retours_copie8/porte/"; ou=lambda n:Image.open(p+n+".jpg")
a=ou(N+"_fhp").crop((0,50,926,520)); b=ou(N+"_p34").crop((0,40,1638,560)); b=b.resize((int(b.width*.85),int(b.height*.85))); c=ou(N+"_n02").crop((0,180,2000,640)).resize((1400,322)); d=ou(N+"_siege"); d=d.resize((1400,int(1400*d.height/d.width)))
W=1400; R=Image.new("RGB",(W+940,b.height+c.height+10+d.height)); R.paste(b,(0,0)); R.paste(c,(0,b.height+5)); R.paste(d,(0,b.height+c.height+10)); R.paste(a,(W+8,0)); a2=ou("g0_fhp").crop((464,50,926,520)); R.paste(a2,(W+8+464,480)); R.save("refonte/retours_copie8/prise/%s.jpg"%N,quality=90); print(R.size)
P
