# usage: grep_pdf.py regex file...   prints matching lines with context and page number
import sys, re, warnings
warnings.filterwarnings("ignore")
import pymupdf as fitz
rx=re.compile(sys.argv[1], re.I); ctx=2
for f in sys.argv[2:]:
    d=fitz.open(f)
    print("#######", f.split('/')[-1], len(d), "pages", (d.metadata or {}).get('title'))
    for i,p in enumerate(d):
        L=p.get_text().split('\n')
        hit=set()
        for k,l in enumerate(L):
            if rx.search(l):
                for j in range(max(0,k-ctx),min(len(L),k+ctx+1)): hit.add(j)
        if hit:
            print("--- page",i+1)
            prev=None
            for j in sorted(hit):
                if prev is not None and j!=prev+1: print("   ...")
                print("  ",L[j].encode('ascii','replace').decode()); prev=j
