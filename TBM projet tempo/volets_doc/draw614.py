import warnings
warnings.filterwarnings("ignore")
import pymupdf as fitz
d=fitz.open("refs/pim960/pim960.pdf")
p=d[613]
for k,g in enumerate(p.get_drawings()):
    r=g['rect']
    its=[]
    for it in g['items']:
        if it[0]=='l': its.append("L(%.1f,%.1f)-(%.1f,%.1f)"%(it[1].x,it[1].y,it[2].x,it[2].y))
        elif it[0]=='c': its.append("C(%.1f,%.1f)..(%.1f,%.1f)"%(it[1].x,it[1].y,it[4].x,it[4].y))
        else: its.append(it[0]+str([round(v,1) for v in it[1]]) if it[0]=='re' else it[0])
    print(k,g['type'],'w=%s'%(g.get('width')), 'fill',g.get('fill'), 'rect %.1f %.1f %.1f %.1f'%(r.x0,r.y0,r.x1,r.y1), len(its), ' '.join(its[:8]))
