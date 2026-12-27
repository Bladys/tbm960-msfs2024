import warnings,sys; warnings.filterwarnings("ignore")
import fitz
b=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche"
d=fitz.open(b+r"\empennage\pim980.pdf")
p=int(sys.argv[1]); x0,y0,x1,y1=[float(v) for v in sys.argv[2:6]]
pg=d[p-1]
for i,g in enumerate(pg.get_drawings()):
    r=g['rect']
    if r.x1<x0 or r.x0>x1 or r.y1<y0 or r.y0>y1: continue
    k=''.join(it[0] for it in g['items'])
    print(i,[round(v,1) for v in r],'w%.2f'%(g.get('width') or 0),g['type'],k[:40],len(k),'col',g.get('color'),'fill',g.get('fill'))
