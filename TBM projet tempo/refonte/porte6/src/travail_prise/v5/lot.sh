# lot.sh "<base>" "<var1>" "<var2>" ... : mesures, table n.v, images accolees dans cmp.jpg
. "/h/TBM 980/TBM 960/TBM projet tempo/refonte/env.sh"; cd "/h/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v5"; b="$1"; shift; i=0
for v in "$@"; do (echo "== $v"; $PY run.py mes.py "dict($b,$v)" 2>&1|tail -1|cut -c1-330; [ -n "$NV" ] && $PY run.py nv.py "dict($b,$v)"| sed -n "${NV}p"| cut -c1-120) > l_$i.txt & $PY run.py oeil.py l_$i.jpg "dict($b,$v)" >/dev/null 2>&1 & i=$((i+1)); done; wait; cat l_[0-$((i-1))].txt
$PY - $i <<'P'
import sys; from PIL import Image
n=int(sys.argv[1]); I=[Image.open('l_%d.jpg'%k).crop((0,0,3220,620)) for k in range(n)]; A=Image.new('RGB',(3220,624*n))
for k,i in enumerate(I): A.paste(i,(0,k*624))
A.save('cmp.jpg',quality=92)
P
