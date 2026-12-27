import sys, re, pymupdf
f,pat,ctx=sys.argv[1],sys.argv[2],int(sys.argv[3])
d=pymupdf.open(f); print('pages',len(d), d.metadata.get('title'))
for i,p in enumerate(d):
    t=p.get_text(); L=t.split('\n')
    hit=[k for k,l in enumerate(L) if re.search(pat,l,re.I)]
    done=set()
    for k in hit:
        a,b=max(0,k-ctx),min(len(L),k+ctx+1)
        if any(x in done for x in range(k,k+1)): continue
        done.update(range(a,b)); print('--- page',i+1); print('\n'.join(L[a:b]))
