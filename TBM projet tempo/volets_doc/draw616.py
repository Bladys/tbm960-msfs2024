import warnings, sys
warnings.filterwarnings("ignore")
import pymupdf as fitz
d=fitz.open("refs/pim960/pim960.pdf")
p=d[615]
x0,y0,x1,y1=[float(v) for v in sys.argv[1].split(',')]
for k,g in enumerate(p.get_drawings()):
    r=g['rect']
    if r.x1<x0 or r.x0>x1 or r.y1<y0 or r.y0>y1: continue
    nl=sum(1 for it in g['items'] if it[0]=='l'); nc=sum(1 for it in g['items'] if it[0]=='c')
    print(k,g['type'],'w=%.2f'%(g.get('width') or 0),'rect %.1f %.1f %.1f %.1f'%(r.x0,r.y0,r.x1,r.y1),'L%d C%d'%(nl,nc))
