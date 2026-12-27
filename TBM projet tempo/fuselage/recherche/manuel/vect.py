import fitz,sys,warnings,json
warnings.filterwarnings('ignore')
d=fitz.open(r'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf')
def bez(p0,p1,p2,p3,n=16):
    out=[]
    for i in range(n+1):
        t=i/n; a=(1-t)**3;b=3*(1-t)**2*t;c=3*(1-t)*t*t;e=t**3
        out.append((a*p0[0]+b*p1[0]+c*p2[0]+e*p3[0],a*p0[1]+b*p1[1]+c*p2[1]+e*p3[1]))
    return out
def paths(pn,clip=None,n=16):
    """returns list of dict(poly=[(x,y)...],w=width,color,fill,type)"""
    res=[]
    for g in d[pn-1].get_drawings():
        cur=[];subs=[]
        for it in g['items']:
            if it[0]=='l':
                a=(it[1].x,it[1].y);b=(it[2].x,it[2].y); seg=[a,b]
            elif it[0]=='c':
                seg=bez(*[(q.x,q.y) for q in it[1:5]],n=n)
            elif it[0]=='re':
                r=it[1]; seg=[(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1),(r.x0,r.y0)]
            elif it[0]=='qu':
                q=it[1]; seg=[(q.ul.x,q.ul.y),(q.ur.x,q.ur.y),(q.lr.x,q.lr.y),(q.ll.x,q.ll.y),(q.ul.x,q.ul.y)]
            if cur and abs(cur[-1][0]-seg[0][0])<1e-3 and abs(cur[-1][1]-seg[0][1])<1e-3:
                cur+=seg[1:]
            else:
                if cur: subs.append(cur)
                cur=list(seg)
        if cur: subs.append(cur)
        for s in subs:
            xs=[p[0] for p in s]; ys=[p[1] for p in s]
            bb=(min(xs),min(ys),max(xs),max(ys))
            if clip and (bb[2]<clip[0] or bb[0]>clip[2] or bb[3]<clip[1] or bb[1]>clip[3]): continue
            res.append(dict(poly=s,bb=bb,w=g.get('width'),color=g.get('color'),fill=g.get('fill'),type=g['type']))
    return res
if __name__=='__main__':
    pn=int(sys.argv[1]); clip=tuple(float(v) for v in sys.argv[2].split(',')) if len(sys.argv)>2 else None
    for i,p in enumerate(paths(pn,clip,n=4)):
        print(i,p['type'],None if p['w'] is None else round(p['w'],3),p['fill'],'bb',[round(v,2) for v in p['bb']],'n',len(p['poly']),[(round(x,2),round(y,2)) for x,y in p['poly']][:40])
