import sys,re,warnings
warnings.filterwarnings('ignore')
import fitz
sys.stdout.reconfigure(encoding='utf-8')
d=fitz.open(sys.argv[1]); print('pages',len(d))
rx=re.compile(sys.argv[2]) if len(sys.argv)>2 else None
for i,p in enumerate(d):
    t=p.get_text()
    if rx is None or rx.search(t): print('=== page',i+1); print(re.sub(r'\n\s*\n+','\n',t))
