import sys,re,warnings
warnings.filterwarnings('ignore')
import fitz
sys.stdout.reconfigure(encoding='utf-8')
T=r'C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/webfetch-1797937428221-go7cm9.pdf'
d=fitz.open(T)
SK=re.compile(r"^(Section \d+A?|Limitations|Description|Normal Procedures|Emergency Procedures|Pilot.s Operating Handbook|POH TBM 980.*|PIM - DO NOT.*|General|Weight and Balance)$")
def page(n,mx=6000):
    L=[l.strip() for l in d[n-1].get_text().splitlines() if l.strip() and not SK.match(l.strip())]
    return re.sub(r'\.{4,}','...',' '.join(L))[:mx]
if sys.argv[1]=='p':
    for a in sys.argv[2].split(','):
        lo,_,hi=a.partition('-')
        for n in range(int(lo),int(hi or lo)+1): print('####',n,page(n,int(sys.argv[3]) if len(sys.argv)>3 else 6000)); print()
else:
    r=re.compile(sys.argv[2]); lo,hi=(int(v) for v in (sys.argv[3].split('-') if len(sys.argv)>3 else ('1',str(len(d)))))
    for n in range(lo,hi+1):
        L=[l.strip() for l in d[n-1].get_text().splitlines() if l.strip()]
        for i,l in enumerate(L):
            if r.search(l): print(f'p{n}:',' / '.join(L[max(0,i-1):i+2])[:260])
