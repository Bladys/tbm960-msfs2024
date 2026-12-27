# rendu.py page [page...] [--dpi N] : pages du manuel -> pages/pNNN.png
import sys, fitz
a=sys.argv[1:]
dpi=100
if '--dpi' in a:
    i=a.index('--dpi'); dpi=int(a[i+1]); del a[i:i+2]
doc=fitz.open(r'H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf')
for s in a:
    n=int(s)
    p=doc[n-1]
    px=p.get_pixmap(dpi=dpi)
    f=rf'H:/TBM 980/TBM 960/TBM projet tempo/vol/donnees/pages/p{n:03d}.png'
    px.save(f)
    print(n,p.rect,px.width,px.height,f)
