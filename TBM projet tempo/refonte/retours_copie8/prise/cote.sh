# cote.sh <nom> : photo tracee | la notre sous le soleil de la photo | la notre en lumiere douce
cd "/h/TBM 980/TBM 960/TBM projet tempo"; F=refonte/retours_copie8/prise/sur_trace.py
(NOM=${1}s SO="(.35,.4,-1.)" SOLEIL=2.2 timeout 60 venv/Scripts/python.exe -X utf8 -B $F >/dev/null) & (NOM=$1 timeout 60 venv/Scripts/python.exe -X utf8 -B $F >/dev/null) & wait
venv/Scripts/python.exe - $1 <<'P'
import sys
from PIL import Image
n=sys.argv[1]; p='refonte/retours_copie8/prise/'; a=Image.open(p+n+'s_trace.jpg'); b=Image.open(p+n+'_trace.jpg'); w=747; R=Image.new('RGB',(w*3+12,a.height)); R.paste(a.crop((0,0,w,a.height)),(0,0)); R.paste(a.crop((a.width-w-6,0,a.width-6,a.height)),(w+6,0)); R.paste(b.crop((b.width-w-6,0,b.width-6,b.height)),(2*w+12,0)); R.save(p+n+'_cote.jpg',quality=92)
P
