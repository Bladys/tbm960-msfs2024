# lit les traces vectorielles d'une figure du manuel (positions en points de page)
import sys, pymupdf as fitz
d=fitz.open(sys.argv[1]); pg=d[int(sys.argv[2])-1]
x0,y0,x1,y1=[float(v) for v in sys.argv[3:7]]
for i,t in enumerate(pg.get_drawings()):
    r=t['rect']
    if r.x1<x0 or r.x0>x1 or r.y1<y0 or r.y0>y1: continue
    pts=[]
    for it in t['items']:
        if it[0]=='l': pts+= [(round(it[1].x,1),round(it[1].y,1)),(round(it[2].x,1),round(it[2].y,1))]
        elif it[0]=='c': pts+= [('c',round(it[1].x,1),round(it[1].y,1)),(round(it[4].x,1),round(it[4].y,1))]
        elif it[0]=='re': pts.append(('re',[round(v,1) for v in it[1]]))
        elif it[0]=='qu': pts.append(('qu',[(round(p.x,1),round(p.y,1)) for p in (it[1].ul,it[1].ur,it[1].lr,it[1].ll)]))
    print(i,'w',t['width'],'fill',t['fill'],'bbox',[round(v,1) for v in r],pts[:14], '...' if len(pts)>14 else '')
