import sys,re,warnings
warnings.filterwarnings('ignore')
import fitz
sys.stdout.reconfigure(encoding='utf-8')
d=fitz.open(sys.argv[1])
for a in sys.argv[2].split(','):
    lo,_,hi=a.partition('-'); hi=hi or lo
    for n in range(int(lo),int(hi)+1):
        L=[l.strip() for l in d[n-1].get_text().splitlines() if l.strip()]
        L=[l for l in L if not re.match(r'TCDS No|TE\.CERT|Proprietary|An agency|Issue: |Date: ',l)]
        print('=== page',n,' | '.join(L)); print()
