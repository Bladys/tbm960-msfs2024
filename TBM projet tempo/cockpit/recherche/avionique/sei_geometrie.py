import sys, collections, math
import pymupdf as fitz
doc=fitz.open(sys.argv[1])
for p in (751,752):
    pg=doc[p-1]
    ds=pg.get_drawings()
    print('page',p,'dessins',len(ds))
    c=collections.Counter()
    for x in ds:
        f=x.get('fill'); s=x.get('color')
        h=lambda v: None if v is None else '#%02x%02x%02x'%tuple(round(255*a) for a in v)
        c[(h(f),h(s))]+=1
    for k,v in c.most_common(20): print('  remplissage/trait',k,v)
    # cadres noirs
    fr=[x['rect'] for x in ds if x.get('fill')==(0,0,0) and x['rect'].width>60 and x['rect'].height>40]
    for r in fr: print('  cadre', [round(v,1) for v in r], 'l/h', round(r.width/r.height,3))
