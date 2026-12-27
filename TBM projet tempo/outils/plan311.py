import pymupdf, json, sys
d=pymupdf.open(sys.argv[1]); p=d[310]
G=[]
for k,g in enumerate(p.get_drawings()):
    r=g['rect']
    pts=[]
    for it in g['items']:
        if it[0]=='l': pts+= [(it[1].x,it[1].y),(it[2].x,it[2].y)]
        elif it[0]=='c':
            a,b,c,e=it[1:5]
            for t in (0,.25,.5,.75,1):
                u=1-t
                pts.append((u**3*a.x+3*u*u*t*b.x+3*u*t*t*c.x+t**3*e.x, u**3*a.y+3*u*u*t*b.y+3*u*t*t*c.y+t**3*e.y))
        elif it[0]=='re': q=it[1]; pts+=[(q.x0,q.y0),(q.x1,q.y0),(q.x1,q.y1),(q.x0,q.y1)]
        elif it[0]=='qu': q=it[1]; pts+=[(q.ul.x,q.ul.y),(q.ur.x,q.ur.y),(q.lr.x,q.lr.y),(q.ll.x,q.ll.y)]
    G.append(dict(k=k,r=[round(v,2) for v in r],w=g.get('width'),n=len(pts),pts=pts,c=g.get('color'),f=g.get('fill')))
json.dump(G,open(sys.argv[2],'w'))
for g in G:
    r=g['r']
    if r[1]>150 and r[3]<440: print(g['k'],r,g['w'],g['n'],g['c'],g['f'])
