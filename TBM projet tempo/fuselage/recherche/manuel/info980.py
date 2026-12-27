import sys,re,warnings
warnings.filterwarnings('ignore')
import fitz
sys.stdout.reconfigure(encoding='utf-8')
d=fitz.open(sys.argv[1]); print('pages',len(d),d.metadata)
for n in list(range(0,14)):
    if n<len(d): print('---',n+1,' '.join(d[n].get_text().split())[:900])
